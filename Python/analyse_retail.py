"""
analyse_retail.py
-----------------
Retail Business Performance Analysis
Queries SQLite database, produces 6 analytical charts,
and exports Power BI-ready CSV datasets.

Author: Shree Hari Stalin
Project: Retail Business Performance Analysis
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pathlib import Path
import os
import warnings
warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent.parent
DB_PATH     = BASE_DIR / "data" / "retail.db"
SQL_PATH    = BASE_DIR / "sql" / "retail_queries.sql"
CHART_DIR   = BASE_DIR / "output" / "charts"
EXPORT_DIR  = BASE_DIR / "output" / "powerbi_exports"
CHART_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# ── Style ──────────────────────────────────────────────────────────────────────
NAVY        = "#1B3A6B"
BLUE        = "#2E86C1"
TEAL        = "#1A7A6E"
AMBER       = "#D4A017"
RED         = "#C0392B"
GREEN       = "#1A7A4A"
LIGHT_GREY  = "#F5F6FA"
PALETTE     = [NAVY, BLUE, TEAL, AMBER, RED, GREEN]

plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "font.size":        11,
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "figure.dpi":       150,
})

MONTH_ABBR = ["Jan","Feb","Mar","Apr","May","Jun",
              "Jul","Aug","Sep","Oct","Nov","Dec"]


# ── Database helpers ───────────────────────────────────────────────────────────
def load_views(conn):
    sql = SQL_PATH.read_text()
    for stmt in sql.split(";"):
        lines = [l for l in stmt.splitlines() if not l.strip().startswith("--")]
        clean = "\n".join(lines).strip()
        if "CREATE VIEW" in clean.upper():
            try:
                conn.execute(clean)
            except Exception:
                pass
    conn.commit()

def q(conn, sql, params=()):
    return pd.read_sql(sql, conn, params=params)


# ── Chart 1: Monthly Revenue & Gross Profit Trend ─────────────────────────────
def chart_monthly_trend(conn):
    df = q(conn, "SELECT * FROM vw_monthly_revenue ORDER BY month")
    fig, ax1 = plt.subplots(figsize=(12, 5))

    ax1.bar(df["month"], df["total_revenue"]/1e6, color=BLUE, alpha=0.7, label="Revenue (€M)", width=0.6)
    ax1.set_ylabel("Revenue (€M)", color=NAVY)
    ax1.tick_params(axis="y", labelcolor=NAVY)
    ax1.set_xticks(df["month"])
    ax1.set_xticklabels(MONTH_ABBR)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:.1f}M"))

    ax2 = ax1.twinx()
    ax2.plot(df["month"], df["gross_margin_pct"], color=AMBER, linewidth=2.5,
             marker="o", markersize=6, label="Gross Margin %")
    ax2.set_ylabel("Gross Margin %", color=AMBER)
    ax2.tick_params(axis="y", labelcolor=AMBER)
    ax2.set_ylim(30, 60)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax2.spines["right"].set_visible(True)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

    plt.title("Monthly Revenue & Gross Margin Trend — FY2024", fontsize=14, fontweight="bold", color=NAVY, pad=15)
    plt.tight_layout()
    path = CHART_DIR / "01_monthly_revenue_trend.png"
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✅  Chart 1 saved: {path.name}")


# ── Chart 2: Revenue by Region (Full Year) ────────────────────────────────────
def chart_region_revenue(conn):
    df = q(conn, """
        SELECT region_name, SUM(revenue) AS revenue, SUM(gross_profit) AS gross_profit
        FROM vw_region_performance GROUP BY region_name ORDER BY revenue DESC
    """)
    df["margin_pct"] = (df["gross_profit"] / df["revenue"] * 100).round(1)

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(df["region_name"], df["revenue"]/1e6, color=PALETTE[:len(df)], edgecolor="white")

    for bar, margin in zip(bars, df["margin_pct"]):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
                f"  €{bar.get_width():.1f}M  |  Margin: {margin}%",
                va="center", fontsize=10, color=NAVY)

    ax.set_xlabel("Revenue (€M)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:.0f}M"))
    ax.set_xlim(0, df["revenue"].max()/1e6 * 1.35)
    plt.title("FY2024 Revenue by Region", fontsize=14, fontweight="bold", color=NAVY, pad=15)
    plt.tight_layout()
    path = CHART_DIR / "02_revenue_by_region.png"
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✅  Chart 2 saved: {path.name}")


# ── Chart 3: Category Performance — Revenue vs Margin ────────────────────────
def chart_category_performance(conn):
    df = q(conn, """
        SELECT category,
               SUM(revenue) AS revenue,
               SUM(gross_profit) AS gross_profit,
               SUM(units_sold) AS units_sold
        FROM vw_category_performance GROUP BY category ORDER BY revenue DESC
    """)
    df["margin_pct"] = (df["gross_profit"] / df["revenue"] * 100).round(1)

    fig, ax = plt.subplots(figsize=(10, 5))
    x = range(len(df))
    bars = ax.bar(x, df["revenue"]/1e6, color=PALETTE[:len(df)], width=0.5, edgecolor="white")

    ax2 = ax.twinx()
    ax2.plot(x, df["margin_pct"], color=AMBER, linewidth=2.5, marker="D",
             markersize=8, zorder=5, label="Gross Margin %")
    ax2.set_ylabel("Gross Margin %", color=AMBER)
    ax2.tick_params(axis="y", labelcolor=AMBER)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax2.spines["right"].set_visible(True)

    ax.set_xticks(x)
    ax.set_xticklabels(df["category"], rotation=20, ha="right")
    ax.set_ylabel("Revenue (€M)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:.1f}M"))

    for bar in bars:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f"€{bar.get_height():.1f}M", ha="center", va="bottom", fontsize=9, color=NAVY)

    plt.title("Product Category: Revenue vs Gross Margin — FY2024",
              fontsize=14, fontweight="bold", color=NAVY, pad=15)
    plt.tight_layout()
    path = CHART_DIR / "03_category_performance.png"
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✅  Chart 3 saved: {path.name}")


# ── Chart 4: Top 10 Products by Revenue ──────────────────────────────────────
def chart_top_products(conn):
    df = q(conn, "SELECT * FROM vw_top_products LIMIT 10")

    fig, ax = plt.subplots(figsize=(11, 6))
    colors = [BLUE if i % 2 == 0 else TEAL for i in range(len(df))]
    bars = ax.barh(df["product_name"], df["ytd_revenue"]/1000, color=colors, edgecolor="white")

    for bar, margin in zip(bars, df["margin_pct"]):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                f"  €{bar.get_width():.0f}K  |  {margin:.0f}% margin",
                va="center", fontsize=9, color=NAVY)

    ax.set_xlabel("Revenue (€K)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:.0f}K"))
    ax.set_xlim(0, df["ytd_revenue"].max()/1000 * 1.4)
    ax.invert_yaxis()
    plt.title("Top 10 Products by YTD Revenue — FY2024",
              fontsize=14, fontweight="bold", color=NAVY, pad=15)
    plt.tight_layout()
    path = CHART_DIR / "04_top_10_products.png"
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✅  Chart 4 saved: {path.name}")


# ── Chart 5: Customer Segment Revenue Split ───────────────────────────────────
def chart_segment_analysis(conn):
    df = q(conn, """
        SELECT segment,
               SUM(revenue) AS revenue,
               SUM(num_orders) AS orders,
               AVG(avg_order_value) AS avg_order_value,
               SUM(num_customers) AS customers
        FROM vw_segment_analysis GROUP BY segment
    """)
    df = df.sort_values("revenue", ascending=False)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Pie chart
    wedge_colors = [NAVY, BLUE, TEAL]
    wedges, texts, autotexts = ax1.pie(
        df["revenue"], labels=df["segment"],
        autopct="%1.1f%%", colors=wedge_colors,
        startangle=90, pctdistance=0.75,
        wedgeprops=dict(edgecolor="white", linewidth=2)
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontweight("bold")
    ax1.set_title("Revenue Share by Segment", fontweight="bold", color=NAVY)

    # Avg order value bar
    bars = ax2.bar(df["segment"], df["avg_order_value"], color=wedge_colors, edgecolor="white", width=0.5)
    for bar in bars:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f"€{bar.get_height():.0f}", ha="center", va="bottom", fontsize=11, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Avg Order Value (€)")
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{x:.0f}"))
    ax2.set_title("Average Order Value by Segment", fontweight="bold", color=NAVY)

    fig.suptitle("Customer Segment Analysis — FY2024", fontsize=14, fontweight="bold", color=NAVY, y=1.02)
    plt.tight_layout()
    path = CHART_DIR / "05_customer_segment_analysis.png"
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✅  Chart 5 saved: {path.name}")


# ── Chart 6: Quarterly Performance Heatmap ───────────────────────────────────
def chart_quarterly_heatmap(conn):
    df = q(conn, """
        SELECT p.category, f.quarter, ROUND(SUM(f.revenue)/1000, 1) AS revenue_k
        FROM fact_sales f
        JOIN dim_product p ON p.product_id = f.product_id
        GROUP BY p.category, f.quarter
    """)
    pivot = df.pivot(index="category", columns="quarter", values="revenue_k")
    pivot.columns = [f"Q{c}" for c in pivot.columns]

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="Blues",
                linewidths=0.5, linecolor="white",
                annot_kws={"size": 11, "weight": "bold"},
                cbar_kws={"label": "Revenue (€K)"}, ax=ax)
    ax.set_title("Revenue (€K) by Category & Quarter — FY2024",
                 fontsize=14, fontweight="bold", color=NAVY, pad=15)
    ax.set_xlabel("")
    ax.set_ylabel("")
    plt.tight_layout()
    path = CHART_DIR / "06_quarterly_heatmap.png"
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  ✅  Chart 6 saved: {path.name}")


# ── Power BI CSV Exports ───────────────────────────────────────────────────────
def export_powerbi_csvs(conn):
    exports = {
        "monthly_revenue.csv":      "SELECT * FROM vw_monthly_revenue ORDER BY month",
        "region_performance.csv":   "SELECT * FROM vw_region_performance ORDER BY month",
        "category_performance.csv": "SELECT * FROM vw_category_performance ORDER BY month",
        "top_products.csv":         "SELECT * FROM vw_top_products",
        "segment_analysis.csv":     "SELECT * FROM vw_segment_analysis ORDER BY month",
        "quarterly_summary.csv":    "SELECT * FROM vw_quarterly_summary ORDER BY quarter",
        "fact_sales_full.csv":      """
            SELECT f.sale_date, f.year, f.month, f.quarter,
                   c.customer_name, c.segment,
                   p.product_name, p.category,
                   r.region_name, r.market_tier,
                   f.quantity, f.unit_price, f.revenue, f.cogs, f.gross_profit
            FROM fact_sales f
            JOIN dim_customer c ON c.customer_id = f.customer_id
            JOIN dim_product  p ON p.product_id  = f.product_id
            JOIN dim_region   r ON r.region_id   = f.region_id
        """,
    }
    print("\n📤  Exporting Power BI CSVs...")
    for fname, sql in exports.items():
        df = pd.read_sql(sql, conn)
        path = EXPORT_DIR / fname
        df.to_csv(path, index=False)
        print(f"  ✅  {fname:<35} {len(df):>6} rows")


# ── Main ───────────────────────────────────────────────────────────────────────
def main():
    print(f"\n🔗  Connecting to: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)

    print("📊  Loading SQL views...")
    load_views(conn)

    print("\n📈  Generating charts...")
    chart_monthly_trend(conn)
    chart_region_revenue(conn)
    chart_category_performance(conn)
    chart_top_products(conn)
    chart_segment_analysis(conn)
    chart_quarterly_heatmap(conn)

    export_powerbi_csvs(conn)
    conn.close()

    print(f"\n✅  All outputs saved to: {BASE_DIR / 'output'}")
    print(f"    Charts:          {CHART_DIR}")
    print(f"    Power BI CSVs:   {EXPORT_DIR}\n")


if __name__ == "__main__":
    main()
