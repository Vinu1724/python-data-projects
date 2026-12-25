# Job Application Tracker

A Python command-line tool to track job applications, statuses and response rate during a job search.

## Tools
Python, Pandas, CSV

## Features
- Add applications with company, role and source (Naukri, LinkedIn, Superset, referral)
- Update status: Applied, Assessment, Interview, Offer, Rejected
- Summary funnel with total applications and response rate

## Run
```bash
pip install pandas
python main.py add "Cognizant" "Analyst Trainee" "Superset"
python main.py update 1 Interview
python main.py summary
```
