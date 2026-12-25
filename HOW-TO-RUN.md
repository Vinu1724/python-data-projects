# How to run your Python projects

## One-time setup (Windows / Mac)
1. Install Python from python.org (tick "Add Python to PATH" on Windows).
2. Install VS Code from code.visualstudio.com.
3. Unzip `vinayak-python-projects.zip` anywhere, e.g. Documents.
4. Open a terminal in the unzipped folder:
   - Windows: Shift + right-click in folder → "Open PowerShell window here"
   - Mac: right-click folder → Services → New Terminal at Folder
5. Install libraries once:
   ```bash
   pip install pandas numpy matplotlib
   ```

## Project 1: Gym Member Retention Analysis
```bash
cd gym-member-retention-analysis
python main.py
```
Output: churn rates and revenue printed in terminal, plus
`gym_members.csv` and `retention_insights.png` chart created in the folder.

## Project 2: E-commerce Sales Analysis (Python + SQL)
```bash
cd ecommerce-sales-analysis-sql
python main.py
```
Output: SQL results printed (revenue by category, top cities, discount
analysis), plus `orders.csv`, `sales.db` and `monthly_revenue.png`.

## Project 3: Job Application Tracker
```bash
cd job-application-tracker
python main.py add "Cognizant" "Analyst Trainee" "Superset"
python main.py add "TCS" "Data Analyst" "Naukri"
python main.py update 1 Interview
python main.py list
python main.py summary
```

## Project 4: GymDesk business web app (hostable)
```bash
cd gymdesk-business-app
python app.py
```
Open http://localhost:8000 in your browser. No libraries needed.
Stop it with Ctrl + C.

To host it publicly for free, follow the Render steps in
`gymdesk-business-app/README.md` (push to GitHub, start command `python app.py`).

## Put them on GitHub (important for your profile)
1. Create a free account on github.com.
2. Create one repository per project (or one `python-projects` repo).
3. Upload each folder's files (main.py / app.py, README.md, chart images).
4. Add the GitHub links to your LinkedIn Projects section and resume.
Recruiters click GitHub links — a hosted GymDesk URL plus code on GitHub
is much stronger than project names alone.
