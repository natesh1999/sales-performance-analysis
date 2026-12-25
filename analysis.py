import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pandas as pd
from common import bar_chart, run_sql

df = pd.read_csv(HERE / "sales.csv")
print(f"Rows: {len(df)} | Missing values: {df.isna().sum().sum()} | Duplicate IDs: {df.order_id.duplicated().sum()}")

df["revenue"] = df.quantity * df.unit_price
df["profit"] = df.quantity * (df.unit_price - df.unit_cost)
df["month"] = df.order_date.str[:7]

print("\n== KPIs ==")
print(f"Revenue (INR): {df.revenue.sum():,}")
print(f"Profit (INR): {df.profit.sum():,}")
print(f"Profit margin: {df.profit.sum() / df.revenue.sum():.1%}")
print(f"Orders: {len(df):,}")
print(f"Average order value (INR): {df.revenue.mean():,.0f}")

run_sql(df, "sales", HERE / "queries.sql")

charts = HERE / "charts"
bar_chart(df.groupby("month").revenue.sum() / 1e6, "Monthly revenue", "INR million", charts / "monthly_revenue.png", "line")
bar_chart(df.groupby("region").revenue.sum().sort_values(ascending=False) / 1e6, "Revenue by region", "INR million", charts / "revenue_by_region.png")
