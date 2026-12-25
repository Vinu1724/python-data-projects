"""E-commerce Sales Analysis with Python + SQL
Loads synthetic order data into SQLite, answers business questions with SQL,
and visualises monthly revenue and top categories.
Skills: Python, Pandas, SQL, SQLite, Matplotlib, aggregations, joins, GROUP BY.
"""
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
n = 5000
categories = ["Electronics", "Fashion", "Fitness", "Home", "Beauty"]
df = pd.DataFrame({
    "order_id": range(10001, 10001 + n),
    "order_date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n), unit="D"),
    "city": rng.choice(["Mumbai", "Pune", "Thane", "Navi Mumbai", "Delhi", "Bengaluru"], n),
    "category": rng.choice(categories, n, p=[0.30, 0.25, 0.18, 0.15, 0.12]),
    "quantity": rng.integers(1, 5, n),
    "unit_price_inr": rng.integers(299, 15000, n),
    "discount_pct": rng.choice([0, 5, 10, 15, 20], n),
})
df["revenue_inr"] = (df.quantity * df.unit_price_inr * (1 - df.discount_pct / 100)).round(2)
df.to_csv("orders.csv", index=False)

con = sqlite3.connect("sales.db")
df.to_sql("orders", con, if_exists="replace", index=False)

queries = {
    "Revenue by category": """
        SELECT category, COUNT(*) AS orders, ROUND(SUM(revenue_inr),0) AS revenue_inr
        FROM orders GROUP BY category ORDER BY revenue_inr DESC""",
    "Top cities by revenue": """
        SELECT city, COUNT(*) AS orders, ROUND(SUM(revenue_inr),0) AS revenue_inr
        FROM orders GROUP BY city ORDER BY revenue_inr DESC LIMIT 5""",
    "Average order value by discount": """
        SELECT discount_pct, COUNT(*) AS orders, ROUND(AVG(revenue_inr),0) AS avg_order_value
        FROM orders GROUP BY discount_pct ORDER BY discount_pct""",
}
for title, q in queries.items():
    print("\n" + title)
    print(pd.read_sql(q, con).to_string(index=False))

monthly = pd.read_sql("""
    SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(revenue_inr),0) AS revenue
    FROM orders GROUP BY month ORDER BY month""", con)
monthly.plot(x="month", y="revenue", kind="line", marker="o", figsize=(10, 4), legend=False)
plt.title("Monthly revenue (INR)"); plt.xticks(rotation=45); plt.tight_layout()
plt.savefig("monthly_revenue.png", dpi=150)
print("\nSaved orders.csv, sales.db and monthly_revenue.png")
