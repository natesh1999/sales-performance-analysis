"""Sales pipeline: validate -> load star schema -> run SQL -> statistics -> Excel report.
Run:  python analysis.py
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl.chart import LineChart, Reference

HERE = Path(__file__).resolve().parent


def load_and_validate(path):
    """Read the CSV and stop with a clear message if the data is bad."""
    df = pd.read_csv(path)
    checks = {
        "no missing values": not df.isna().any().any(),
        "unique order IDs": df.order_id.is_unique,
        "positive quantity": (df.quantity > 0).all(),
        "cost not above price": (df.unit_cost <= df.unit_price).all(),
        "valid dates": pd.to_datetime(df.order_date, errors="coerce").notna().all(),
    }
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise ValueError(f"Data checks failed: {', '.join(failed)}")
    print(f"Data checks passed ({len(df):,} rows)")
    return df


def build_database(df):
    con = sqlite3.connect(":memory:")
    df.to_sql("raw_sales", con, index=False)
    con.executescript((HERE / "sql" / "schema.sql").read_text(encoding="utf-8"))
    return con


def run_queries(con):
    """Return {name: DataFrame} for every '-- name:' block in queries.sql."""
    text = (HERE / "sql" / "queries.sql").read_text(encoding="utf-8")
    results = {}
    for block in text.split("-- name:")[1:]:
        name, query = block.split("\n", 1)
        results[name.strip()] = pd.read_sql_query(query, con)
    return results


def permutation_test(a, b, rounds=5000, seed=1):
    """Two-sided p-value for the difference in means between two groups."""
    rng = np.random.default_rng(seed)
    observed = abs(a.mean() - b.mean())
    pooled = np.concatenate([a, b])
    extreme = 0
    for _ in range(rounds):
        rng.shuffle(pooled)
        extreme += abs(pooled[:len(a)].mean() - pooled[len(a):].mean()) >= observed
    return (extreme + 1) / (rounds + 1)


def export_excel(results, path):
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, table in results.items():
            table.to_excel(writer, sheet_name=name, index=False)
            sheet = writer.sheets[name]
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = 18
        sheet = writer.sheets["monthly_trend"]
        chart = LineChart()
        chart.title = "Monthly revenue"
        chart.add_data(Reference(sheet, min_col=2, min_row=1, max_row=13), titles_from_data=True)
        chart.set_categories(Reference(sheet, min_col=1, min_row=2, max_row=13))
        chart.x_axis.delete = chart.y_axis.delete = False
        sheet.add_chart(chart, "G2")


def main():
    df = load_and_validate(HERE / "sales.csv")
    con = build_database(df)

    total = pd.read_sql_query(
        "SELECT SUM(revenue) AS revenue, SUM(profit) AS profit, COUNT(*) AS orders FROM sales_view", con).iloc[0]
    print(f"\nRevenue (INR): {total.revenue:,.0f}")
    print(f"Profit (INR): {total.profit:,.0f}")
    print(f"Profit margin: {total.profit / total.revenue:.1%}")
    print(f"Average order value (INR): {total.revenue / total.orders:,.0f}")

    results = run_queries(con)
    for name, table in results.items():
        print(f"\n== {name} ==\n{table.to_string(index=False)}")

    revenue = df.quantity * df.unit_price
    south, east = revenue[df.region == "South"].to_numpy(), revenue[df.region == "East"].to_numpy()
    p = permutation_test(south, east)
    print("\n== Is average order value different in South and East? ==")
    print(f"South: {south.mean():,.0f} | East: {east.mean():,.0f} | p-value: {p:.3f}")
    print("Significant at 5%." if p < 0.05 else "Not significant at 5%: the gap may be chance.")

    export_excel(results, HERE / "sales_report.xlsx")
    con.close()
    print("\nSaved sales_report.xlsx")


if __name__ == "__main__":
    main()
