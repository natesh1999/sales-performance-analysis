"""Builds dashboard.png from sales.csv:  python dashboard.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
BG, CARD, EDGE, TEXT, MUTED, BLUE, TEAL = "#0b2239", "#12385c", "#2f7fc1", "#ffffff", "#b8d4ee", "#29a9f5", "#3fe0c5"
COLORS = ["#29a9f5", "#3fe0c5", "#7f9cff", "#c58cf5"]

df = pd.read_csv(HERE / "sales.csv")
df["revenue"] = df.quantity * df.unit_price
df["profit"] = df.quantity * (df.unit_price - df.unit_cost)
df["month"] = pd.to_datetime(df.order_date).dt.month
revenue, profit = df.revenue.sum(), df.profit.sum()
monthly = df.groupby("month").revenue.sum() / 1e6
regions = df.groupby("region")[["revenue", "profit"]].sum().sort_values("revenue", ascending=False)
products = df.groupby("product").profit.sum().sort_values() / 1e6

plt.rcParams.update({"text.color": TEXT, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "font.size": 11})
fig = plt.figure(figsize=(16, 10.5), facecolor=BG)


def card(x, y, w, h, title=None):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008",
                                      facecolor=CARD, edgecolor=EDGE, transform=fig.transFigure, zorder=-1))
    if title:
        fig.text(x + 0.012, y + h - 0.035, title, fontsize=15, fontweight="bold")


def axes(x, y, w, h):
    ax = fig.add_axes([x, y, w, h], facecolor="none")
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    return ax


fig.text(0.025, 0.945, "Sales Performance Analysis", fontsize=28, fontweight="bold")
fig.text(0.025, 0.915, "Revenue, Profit and Sales Insights | 2025 | Synthetic practice data", fontsize=13, color=MUTED)

kpis = [("Total Revenue", f"\u20b9{revenue / 1e6:.1f}M"), ("Total Profit", f"\u20b9{profit / 1e6:.1f}M"),
        ("Profit Margin", f"{profit / revenue:.1%}"), ("Total Orders", f"{len(df):,}")]
for i, (label, value) in enumerate(kpis):
    x = 0.025 + i * 0.24
    card(x, 0.775, 0.23, 0.115)
    fig.text(x + 0.115, 0.853, label, ha="center", fontsize=13, color=MUTED)
    fig.text(x + 0.115, 0.797, value, ha="center", fontsize=28, fontweight="bold")

card(0.025, 0.405, 0.555, 0.35, "Monthly Revenue Trend (\u20b9 Millions)")
ax = axes(0.065, 0.445, 0.495, 0.245)
ax.plot(monthly.index, monthly.values, color=BLUE, marker="o", linewidth=2.5)
ax.fill_between(monthly.index, monthly.values, color=BLUE, alpha=0.2)
ax.set_ylim(0, monthly.max() * 1.25)
ax.set_xticks(range(1, 13), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())
best = monthly.idxmax()
ax.annotate(f"\u20b9{monthly[best]:.1f}M", (best, monthly[best]), xytext=(0, 10),
            textcoords="offset points", ha="center", fontweight="bold")

card(0.59, 0.405, 0.385, 0.35, "Revenue by Region")
ax = fig.add_axes([0.595, 0.42, 0.2, 0.28])
ax.pie(regions.revenue, colors=COLORS, startangle=90, counterclock=False,
       wedgeprops={"width": 0.38, "edgecolor": CARD})
ax.text(0, 0, f"\u20b9{revenue / 1e6:.1f}M\nTotal", ha="center", va="center", fontweight="bold", fontsize=13)
for i, (name, row) in enumerate(regions.iterrows()):
    y = 0.645 - i * 0.05
    fig.text(0.805, y, "\u25a0", color=COLORS[i], fontsize=16)
    fig.text(0.822, y + 0.002, f"{name}  \u20b9{row.revenue / 1e6:.1f}M ({row.revenue / revenue:.1%})")

card(0.025, 0.025, 0.32, 0.36, "Product Performance (by Profit)")
ax = axes(0.095, 0.075, 0.22, 0.25)
bars = ax.barh(products.index, products.values, color=BLUE)
ax.bar_label(bars, labels=[f"\u20b9{v:.1f}M" for v in products], padding=4)
ax.set_xlim(0, products.max() * 1.25)
ax.set_xlabel("Profit (\u20b9 Millions)")

card(0.355, 0.025, 0.32, 0.36, "Profit by Region (and margin)")
ax = axes(0.39, 0.075, 0.27, 0.25)
bars = ax.bar(regions.index, regions.profit / 1e6, color=BLUE)
ax.bar_label(bars, labels=[f"\u20b9{p / 1e6:.1f}M\n{p / r:.1%}" for r, p in zip(regions.revenue, regions.profit)], padding=3)
ax.set_ylim(0, regions.profit.max() / 1e6 * 1.35)

card(0.685, 0.025, 0.29, 0.36, "Key Insights")
top_region, top_product = regions.index[0], products.index[-1]
insights = [
    f"Revenue of \u20b9{revenue / 1e6:.1f}M with a\nprofit margin of {profit / revenue:.1%}.",
    f"{top_region} has the highest revenue:\n\u20b9{regions.revenue.iloc[0] / 1e6:.1f}M ({regions.revenue.iloc[0] / revenue:.1%}).",
    f"{pd.Timestamp(2025, best, 1):%B} is the best month with\n\u20b9{monthly[best]:.1f}M revenue.",
    f"{top_product} gives the most profit:\n\u20b9{products.iloc[-1]:.1f}M ({products.iloc[-1] * 1e6 / profit:.1%} of total).",
]
for i, text in enumerate(insights):
    fig.text(0.7, 0.3 - i * 0.07, "\u2022", color=TEAL, fontsize=18)
    fig.text(0.715, 0.3 - i * 0.07, text, va="center", linespacing=1.4)

fig.savefig(HERE / "dashboard.png", dpi=110, facecolor=BG)
print("Saved dashboard.png")
