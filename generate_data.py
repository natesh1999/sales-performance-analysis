"""Recreates the synthetic dataset. The CSV file is already included,
so you only need this if you want to change the data."""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def save(path, header, rows):
    with open(ROOT / path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def sales():
    random.seed(7)
    products = [("Laptop", "Electronics", 55000), ("Phone", "Electronics", 22000),
                ("Chair", "Furniture", 7000), ("Desk", "Furniture", 12000),
                ("Headphones", "Accessories", 2500)]
    days = [date(2025, 1, 1) + timedelta(n) for n in range(365)]
    weights = [1.8 if d.month in (10, 11) else 1.0 for d in days]  # festive season
    rows = []
    for i, d in enumerate(sorted(random.choices(days, weights, k=2000)), 1):
        product, category, price = random.choice(products)
        region = random.choices(["South", "North", "West", "East"], [35, 27, 23, 15])[0]
        rows.append([f"ORD{i:05d}", d, region, product, category, random.randint(1, 4),
                     price, round(price * random.uniform(0.6, 0.85))])
    save("sales.csv",
         ["order_id", "order_date", "region", "product", "category", "quantity",
          "unit_price", "unit_cost"], rows)


if __name__ == "__main__":
    sales()
    print("Dataset created.")
