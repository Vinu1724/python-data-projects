"""GymDesk - Gym Member Management & Revenue Dashboard
A real-life business web application for gym owners, built with pure Python
(standard library only: http.server + sqlite3). No pip installs needed.

Features:
- Dashboard: active members, monthly revenue, expiring memberships, churn risk
- Add / search / delete members with plan, fee and expiry date
- One-click attendance check-in
- Record payments and see payment history totals
- Churn-risk list: members who have not visited in 14+ days
- Export members to CSV
Run:  python app.py   then open http://localhost:8000
Host: works on Render / Railway / PythonAnywhere (uses PORT env variable).
"""
import csv, io, json, os, sqlite3
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gymdesk.db")
PLANS = {"Monthly": (1500, 30), "Quarterly": (3900, 90), "Annual": (12000, 365)}

def db():
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row; return con

def init():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS members(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT,
      plan TEXT NOT NULL, fee INTEGER NOT NULL, joined_on TEXT NOT NULL,
      expires_on TEXT NOT NULL, last_visit TEXT);
    CREATE TABLE IF NOT EXISTS payments(
      id INTEGER PRIMARY KEY AUTOINCREMENT, member_id INTEGER NOT NULL,
      amount INTEGER NOT NULL, paid_on TEXT NOT NULL, method TEXT DEFAULT 'UPI');
    CREATE TABLE IF NOT EXISTS attendance(
      id INTEGER PRIMARY KEY AUTOINCREMENT, member_id INTEGER NOT NULL, visited_on TEXT NOT NULL);
    """)
    if con.execute("SELECT COUNT(*) FROM members").fetchone()[0] == 0:
        today = date.today()
        demo = [("Aarav Patil","Monthly",2,0),("Sneha Deshmukh","Annual",40,3),("Rohan Shinde","Quarterly",20,16),
                ("Priya Nair","Monthly",18,1),("Karan Mehta","Annual",5,2),("Anjali Gupta","Quarterly",60,21),
                ("Vikram Singh","Monthly",1,0),("Neha Kulkarni","Monthly",25,19)]
        for name, plan, days_ago, last_visit_days in demo:
            fee, days = PLANS[plan]; joined = today - timedelta(days=days_ago)
            cur = con.execute("INSERT INTO members(name,phone,plan,fee,joined_on,expires_on,last_visit) VALUES(?,?,?,?,?,?,?)",
                (name, "98XXXXXXXX", plan, fee, joined.isoformat(), (joined+timedelta(days=days)).isoformat(),
                 (today-timedelta(days=last_visit_days)).isoformat()))
            con.execute("INSERT INTO payments(member_id,amount,paid_on) VALUES(?,?,?)", (cur.lastrowid, fee, joined.isoformat()))
    con.commit(); con.close()

def stats():
    con = db(); today = date.today().isoformat()
    q = lambda s, p=(): con.execute(s, p).fetchone()[0]
    data = {
        "total_members": q("SELECT COUNT(*) FROM members"),
        "active_members": q("SELECT COUNT(*) FROM members WHERE expires_on>=?", (today,)),
        "revenue_this_month": q("SELECT COALESCE(SUM(amount),0) FROM payments WHERE strftime('%Y-%m',paid_on)=strftime('%Y-%m','now')"),
        "expiring_in_7_days": q("SELECT COUNT(*) FROM members WHERE expires_on BETWEEN ? AND date(?,'+7 days')", (today, today)),
        "churn_risk": q("SELECT COUNT(*) FROM members WHERE expires_on>=? AND (last_visit IS NULL OR last_visit < date(?,'-14 days'))", (today, today)),
        "checkins_today": q("SELECT COUNT(*) FROM attendance WHERE visited_on=?", (today,)),
    }
    con.close(); return data

PAGE = """<!DOCTYPE html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>GymDesk</title>
<style>
body{font-family:system-ui,Arial,sans-serif;background:#0f172a;color:#e2e8f0;margin:0;padding:20px}
h1{margin:0}.sub{color:#94a3b8;margin:4px 0 20px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:20px}
.card{background:#1e293b;border-radius:12px;padding:16px}.card b{font-size:26px;display:block;color:#38bdf8}
.card span{color:#94a3b8;font-size:13px}
.panel{background:#1e293b;border-radius:12px;padding:16px;margin-bottom:16px}
input,select,button{padding:10px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#e2e8f0;margin:4px}
button{background:#0284c7;border:0;cursor:pointer;font-weight:600}button:hover{background:#0369a1}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:8px;border-bottom:1px solid #334155;text-align:left}
.risk{color:#f87171;font-weight:700}.ok{color:#4ade80}
</style></head><body>
<h1>🏋️ GymDesk</h1><p class=sub>Gym member management, payments, attendance &amp; churn-risk dashboard</p>
<div class=cards id=cards></div>
<div class=panel><h3>Add member</h3>
<input id=name placeholder="Full name"><input id=phone placeholder="Phone">
<select id=plan><option>Monthly</option><option>Quarterly</option><option>Annual</option></select>
<button onclick=addMember()>Add member</button>
<input id=search placeholder="Search members..." oninput=load()>
<button onclick="location.href='/api/export.csv'">Export CSV</button></div>
<div class=panel><h3>Members</h3><div id=members></div></div>
<script>
const $=id=>document.getElementById(id);
async function api(url,opts){const r=await fetch(url,opts);return r.json()}
async function load(){
 const s=await api('/api/stats');
 $('cards').innerHTML=[['Total members',s.total_members],['Active members',s.active_members],
 ['Revenue this month','₹'+s.revenue_this_month.toLocaleString('en-IN')],
 ['Expiring in 7 days',s.expiring_in_7_days],['Churn risk (no visit 14d+)',s.churn_risk],
 ['Check-ins today',s.checkins_today]].map(x=>`<div class=card><b>${x[1]}</b><span>${x[0]}</span></div>`).join('');
 const q=encodeURIComponent($('search').value);
 const rows=await api('/api/members?q='+q);
 $('members').innerHTML='<table><tr><th>Name</th><th>Plan</th><th>Fee</th><th>Expires</th><th>Last visit</th><th>Status</th><th>Actions</th></tr>'+
 rows.map(m=>`<tr><td>${m.name}</td><td>${m.plan}</td><td>₹${m.fee}</td><td>${m.expires_on}</td><td>${m.last_visit||'-'}</td>
 <td class=${m.risk?'risk':'ok'}>${m.risk?'⚠ Churn risk':'Active'}</td>
 <td><button onclick=act(${m.id},'checkin')>Check-in</button>
 <button onclick=act(${m.id},'pay')>Record payment</button>
 <button onclick=act(${m.id},'delete')>Delete</button></td></tr>`).join('')+'</table>';
}
async function addMember(){await api('/api/members',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({name:$('name').value,phone:$('phone').value,plan:$('plan').value})});$('name').value='';load()}
async function act(id,action){await api(`/api/members/${id}/${action}`,{method:'POST'});load()}
load();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body)); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path); qs = parse_qs(u.query)
        if u.path == "/":
            body = PAGE.encode(); self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", len(body)); self.end_headers(); self.wfile.write(body)
        elif u.path == "/api/stats": self.send_json(stats())
        elif u.path == "/api/members":
            con = db(); today = date.today()
            rows = con.execute("SELECT * FROM members WHERE name LIKE ? ORDER BY id DESC",
                               ("%" + qs.get("q", [""])[0] + "%",)).fetchall(); con.close()
            out = []
            for r in rows:
                m = dict(r)
                m["risk"] = bool(m["expires_on"] >= today.isoformat() and
                                 (not m["last_visit"] or m["last_visit"] < (today - timedelta(days=14)).isoformat()))
                out.append(m)
            self.send_json(out)
        elif u.path == "/api/export.csv":
            con = db(); rows = con.execute("SELECT * FROM members ORDER BY id").fetchall(); con.close()
            buf = io.StringIO(); w = csv.writer(buf)
            w.writerow(["id","name","phone","plan","fee","joined_on","expires_on","last_visit"])
            for r in rows: w.writerow([r[k] for k in r.keys()])
            body = buf.getvalue().encode(); self.send_response(200)
            self.send_header("Content-Type", "text/csv")
            self.send_header("Content-Disposition", "attachment; filename=members.csv")
            self.send_header("Content-Length", len(body)); self.end_headers(); self.wfile.write(body)
        else: self.send_json({"error": "not found"}, 404)
    def do_POST(self):
        u = urlparse(self.path); today = date.today().isoformat(); con = db()
        if u.path == "/api/members":
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            plan = data.get("plan", "Monthly"); fee, days = PLANS.get(plan, PLANS["Monthly"])
            cur = con.execute("INSERT INTO members(name,phone,plan,fee,joined_on,expires_on,last_visit) VALUES(?,?,?,?,?,?,?)",
                (data.get("name", "").strip() or "Unnamed", data.get("phone", ""), plan, fee, today,
                 (date.today() + timedelta(days=days)).isoformat(), today))
            con.execute("INSERT INTO payments(member_id,amount,paid_on) VALUES(?,?,?)", (cur.lastrowid, fee, today))
            con.commit(); con.close(); self.send_json({"ok": True, "id": cur.lastrowid})
        elif u.path.startswith("/api/members/"):
            parts = u.path.split("/"); mid, action = int(parts[3]), parts[4]
            if action == "checkin":
                con.execute("UPDATE members SET last_visit=? WHERE id=?", (today, mid))
                con.execute("INSERT INTO attendance(member_id,visited_on) VALUES(?,?)", (mid, today))
            elif action == "pay":
                row = con.execute("SELECT plan,fee,expires_on FROM members WHERE id=?", (mid,)).fetchone()
                if row:
                    fee, days = PLANS[row["plan"]]
                    base = max(date.today(), date.fromisoformat(row["expires_on"]))
                    con.execute("UPDATE members SET expires_on=? WHERE id=?", ((base + timedelta(days=days)).isoformat(), mid))
                    con.execute("INSERT INTO payments(member_id,amount,paid_on) VALUES(?,?,?)", (mid, fee, today))
            elif action == "delete":
                con.execute("DELETE FROM members WHERE id=?", (mid,))
            con.commit(); con.close(); self.send_json({"ok": True})
        else:
            con.close(); self.send_json({"error": "not found"}, 404)

if __name__ == "__main__":
    init()
    port = int(os.environ.get("PORT", 8000))
    print(f"GymDesk running at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
