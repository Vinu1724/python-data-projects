# Gym Member Retention & Revenue Analysis

Python project analysing 1,200 gym members to understand why members churn and which plans drive revenue.

## Tools
Python, Pandas, NumPy, Matplotlib

## What it does
- Generates and cleans a realistic membership dataset (age, plan, visits, tenure, personal training)
- Calculates churn rate overall, by plan, and by visit frequency
- Calculates active monthly revenue by plan
- Exports charts showing churn vs. visit frequency and revenue by plan

## Key insight
Members visiting 3 or fewer times a month churn at a far higher rate than regulars, so early low-attendance members are the best target for retention offers and trainer check-ins.

## Run
```bash
pip install pandas numpy matplotlib
python main.py
```
