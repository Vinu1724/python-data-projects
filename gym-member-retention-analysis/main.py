"""Gym Member Retention & Revenue Analysis
Analyses synthetic gym membership data to find churn patterns and revenue drivers.
Skills: Python, Pandas, NumPy, Matplotlib, data cleaning, EDA, business insights.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 1200
plans = rng.choice(["Monthly", "Quarterly", "Annual"], n, p=[0.45, 0.30, 0.25])
price = np.select([plans == "Monthly", plans == "Quarterly", plans == "Annual"], [1500, 3900, 12000])
visits = rng.poisson(9, n)
df = pd.DataFrame({
    "member_id": range(1, n + 1),
    "age": rng.integers(16, 61, n),
    "gender": rng.choice(["Male", "Female"], n, p=[0.68, 0.32]),
    "plan": plans,
    "monthly_fee_inr": price / np.select([plans == "Monthly", plans == "Quarterly", plans == "Annual"], [1, 3, 12]),
    "visits_per_month": visits,
    "tenure_months": rng.integers(1, 37, n),
    "personal_training": rng.choice(["Yes", "No"], n, p=[0.22, 0.78]),
})
# Members who visit rarely churn much more often
churn_prob = np.where(df.visits_per_month <= 3, 0.55, np.where(df.visits_per_month <= 7, 0.25, 0.08))
df["churned"] = (rng.random(n) < churn_prob).astype(int)
df.to_csv("gym_members.csv", index=False)

print("Members:", len(df))
print("Overall churn rate: {:.1%}".format(df.churned.mean()))
print("\nChurn by plan:")
print(df.groupby("plan").churned.mean().mul(100).round(1))
print("\nChurn by visit frequency:")
df["visit_band"] = pd.cut(df.visits_per_month, [-1, 3, 7, 100], labels=["0-3", "4-7", "8+"])
print(df.groupby("visit_band", observed=True).churned.mean().mul(100).round(1))
print("\nMonthly revenue by plan (INR):")
print(df[df.churned == 0].groupby("plan").monthly_fee_inr.sum().round(0))

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
df.groupby("visit_band", observed=True).churned.mean().mul(100).plot(kind="bar", ax=axes[0], color="#e4572e")
axes[0].set_title("Churn % by visits per month"); axes[0].set_ylabel("Churn %")
df[df.churned == 0].groupby("plan").monthly_fee_inr.sum().plot(kind="bar", ax=axes[1], color="#17bebb")
axes[1].set_title("Active monthly revenue by plan (INR)")
plt.tight_layout(); plt.savefig("retention_insights.png", dpi=150)
print("\nSaved gym_members.csv and retention_insights.png")
