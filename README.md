# Sales Performance Analysis

**Goal:** Find what drives revenue and profit.

**Data:** `sales.csv`, 2,000 orders from 2025. The data is synthetic, and its patterns were built into the generator, so the findings are for practice only.


## Dashboard

![Sales dashboard](dashboard.png)

Built with Python (Matplotlib) by `dashboard.py`. To rebuild it, run `py dashboard.py` (Windows) or `python dashboard.py` (Mac / Linux) after installing the requirements.

## Run it on your PC
You need [Python 3.10 or newer](https://www.python.org/downloads/) (on Windows, tick **Add python.exe to PATH**). SQL runs in SQLite, which comes with Python.

Click **Code > Download ZIP** (or Fork, then `git clone`), unzip, open a terminal in that folder and run:

**Windows**
```
py -m pip install -r requirements.txt
py analysis.py
```

**Mac / Linux**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
```

The run validates the data, prints the SQL results and saves `sales_report.xlsx`.
Run the tests with `py -m unittest discover -s tests` (Mac / Linux: `python -m unittest discover -s tests`).

## How it works
`sales.csv` -> data quality checks -> star schema in SQLite -> SQL analysis -> statistics -> Excel report

| Technique | Where |
|---|---|
| Star schema (fact and dimension tables), view | `sql/schema.sql` |
| CTEs, running total, moving average, LAG, ROW_NUMBER, Pareto, pivot, HAVING | `sql/queries.sql` |
| Validation, permutation test, Excel export with chart | `analysis.py` |
| Unit tests | `tests/test_analysis.py` |
| Dashboard image | `dashboard.py` |

`generate_data.py` recreates the synthetic data (optional).

## Findings
- Revenue INR 101.0 million, profit INR 28.1 million (27.8% margin), average order INR 50,496.
- South is the top region (INR 34.5 million); East is the lowest (INR 14.6 million).
- November is the best month (INR 16.0 million).
- Laptops give 57.9% of profit; laptops and phones together give 79.5%.
- South's average order is higher than East's, but the gap is not statistically significant (p = 0.53).

## Power BI dashboard (to be built)
Load the CSV with **Get data > Text/CSV**, then add:
- `Revenue = SUMX(sales, sales[quantity] * sales[unit_price])`
- `Profit = SUMX(sales, sales[quantity] * (sales[unit_price] - sales[unit_cost]))`
- `Orders = DISTINCTCOUNT(sales[order_id])`
- `Avg Order Value = DIVIDE([Revenue], [Orders])`
- Line chart by month, bar charts by region and product, region slicer.
