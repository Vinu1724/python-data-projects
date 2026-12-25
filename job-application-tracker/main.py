"""Job Application Tracker (Python CLI)
Track job applications, statuses and follow-ups in a CSV file, with a summary
of your application funnel. Built for a fresher job search.
Skills: Python, Pandas, CSV handling, CLI design, data validation.
Usage:
  python main.py add "Cognizant" "Analyst Trainee" "Superset"
  python main.py update 1 Interview
  python main.py list
  python main.py summary
"""
import os, sys
import pandas as pd

FILE = "applications.csv"
COLUMNS = ["id", "company", "role", "source", "status", "applied_on"]
STATUSES = ["Applied", "Assessment", "Interview", "Offer", "Rejected"]

def load():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)
    return pd.DataFrame(columns=COLUMNS)

def save(df):
    df.to_csv(FILE, index=False)

def add(company, role, source):
    df = load()
    new_id = 1 if df.empty else int(df.id.max()) + 1
    row = {"id": new_id, "company": company, "role": role, "source": source,
           "status": "Applied", "applied_on": pd.Timestamp.today().date()}
    save(pd.concat([df, pd.DataFrame([row])], ignore_index=True))
    print(f"Added #{new_id}: {role} at {company}")

def update(app_id, status):
    if status not in STATUSES:
        print("Status must be one of:", ", ".join(STATUSES)); return
    df = load()
    df.loc[df.id == int(app_id), "status"] = status
    save(df); print(f"Application #{app_id} -> {status}")

def summary():
    df = load()
    if df.empty:
        print("No applications yet."); return
    print(f"Total applications: {len(df)}")
    print(df.status.value_counts().to_string())
    reached = df[df.status.isin(["Assessment", "Interview", "Offer"])].shape[0]
    print(f"Response rate (assessment or beyond): {reached / len(df):.0%}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "summary"
    if cmd == "add": add(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "update": update(sys.argv[2], sys.argv[3])
    elif cmd == "list": print(load().to_string(index=False))
    else: summary()
