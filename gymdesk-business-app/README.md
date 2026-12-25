# GymDesk — Gym Member Management & Revenue Dashboard

A real-life business web application for gym owners, built in pure Python
(standard library only — no pip installs needed).

## Business problem it solves
Small gyms track members in notebooks or Excel, so they miss renewals and
don't notice members who stopped coming until they cancel. GymDesk shows:
- Total and active members
- Revenue collected this month
- Memberships expiring in the next 7 days (renewal follow-ups)
- Churn-risk members who have not visited in 14+ days
- Daily check-ins

Owners can add members (Monthly ₹1,500 / Quarterly ₹3,900 / Annual ₹12,000),
check members in, record payments (which extends expiry automatically),
search members, delete records, and export everything to CSV.

## Tech
Python, http.server, SQLite, HTML/CSS/JavaScript, REST-style JSON API

## Run locally
```bash
python app.py
```
Open http://localhost:8000 — demo members load automatically the first time.

## Host it free
The app reads the `PORT` environment variable, so it deploys as-is.

**Render (recommended):**
1. Push this folder to a GitHub repository.
2. On render.com → New → Web Service → connect the repo.
3. Build command: leave empty. Start command: `python app.py`
4. Deploy — you get a public URL like `https://gymdesk.onrender.com`

**Railway:** New Project → Deploy from GitHub → start command `python app.py`.

**PythonAnywhere:** Upload app.py, create a web app pointing to it.

Note: free tiers may reset the SQLite file on restart. For a real gym,
move the database to a hosted PostgreSQL/MySQL — the SQL structure stays the same.

## API
- `GET /api/stats` — dashboard numbers
- `GET /api/members?q=name` — list/search members with churn-risk flag
- `POST /api/members` — add member `{name, phone, plan}`
- `POST /api/members/<id>/checkin` — attendance check-in
- `POST /api/members/<id>/pay` — record payment, extend expiry
- `POST /api/members/<id>/delete` — delete member
- `GET /api/export.csv` — download members CSV
