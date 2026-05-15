# 🛒 Retail Business Performance Analysis

An end-to-end business intelligence pipeline built with **Python**, **SQL (SQLite)**, and **matplotlib/seaborn** — analysing retail sales performance across regions, product categories, and customer segments, with Power BI-ready exports.

---

## 🎯 Project Overview

This project simulates a real-world MNC retail analytics workflow:

```
Raw Data (SQLite DB) → SQL Analytical Views → Python Analysis → Charts + Power BI Exports
```

It demonstrates core skills required in **Finance Business Analyst**, **FP&A Analyst**, and **Data Analyst** roles:

- Multi-dimensional sales data modelling
- Regional and category performance analysis
- Customer segmentation and profitability analysis
- Automated chart generation for management reporting
- Power BI-ready dataset exports

---

## 🗂 Project Structure

```
retail-business-performance-analysis/
│
├── data/
│   └── retail.db                    # SQLite database (generated)
│
├── sql/
│   ├── setup_retail_database.py     # Generates synthetic data + loads DB
│   └── retail_queries.sql           # 6 analytical SQL views
│
├── python/
│   └── analyse_retail.py            # Analysis + charts + CSV exports
│
├── output/
│   ├── charts/
│   │   ├── 01_monthly_revenue_trend.png
│   │   ├── 02_revenue_by_region.png
│   │   ├── 03_category_performance.png
│   │   ├── 04_top_10_products.png
│   │   ├── 05_customer_segment_analysis.png
│   │   └── 06_quarterly_heatmap.png
│   │
│   └── powerbi_exports/
│       ├── monthly_revenue.csv
│       ├── region_performance.csv
│       ├── category_performance.csv
│       ├── top_products.csv
│       ├── segment_analysis.csv
│       ├── quarterly_summary.csv
│       └── fact_sales_full.csv      # 25,332 transaction rows
│
└── README.md
```

---

## 🧱 Data Architecture

Star schema with 4 tables across 5 regions, 6 categories, 36 products, and 2,000 customers:

| Table | Type | Description |
|---|---|---|
| `dim_region` | Dimension | 5 global regions with market tier classification |
| `dim_product` | Dimension | 36 products across 6 categories with cost and margin |
| `dim_customer` | Dimension | 2,000 customers across Premium, Mid-Market, Budget segments |
| `fact_sales` | Fact | 25,332 sales transactions with revenue, COGS, and gross profit |

---

## 📐 SQL Analytical Views

| View | Purpose |
|---|---|
| `vw_monthly_revenue` | Monthly revenue, gross profit, margin %, unique customers |
| `vw_region_performance` | Revenue and margin by region and month |
| `vw_category_performance` | Revenue and margin by product category and month |
| `vw_top_products` | YTD top products ranked by revenue |
| `vw_segment_analysis` | Revenue, AOV, and order count by customer segment |
| `vw_quarterly_summary` | Quarterly revenue and margin summary |

---

## 📊 Charts Generated

| Chart | Insight |
|---|---|
| Monthly Revenue & Gross Margin Trend | Full year revenue bars + margin % line |
| Revenue by Region | Horizontal bar chart with margin labels |
| Category Performance | Revenue vs gross margin by product category |
| Top 10 Products | Ranked by YTD revenue with margin % |
| Customer Segment Analysis | Revenue share pie + average order value by segment |
| Quarterly Heatmap | Revenue (€K) by category × quarter |

---

## 📤 Power BI Exports

7 CSV files exported and ready to load directly into Power BI:

- `fact_sales_full.csv` — full transaction-level dataset (25,332 rows)
- `monthly_revenue.csv` — aggregated monthly KPIs
- `region_performance.csv` — regional breakdown by month
- `category_performance.csv` — category breakdown by month
- `top_products.csv` — product ranking table
- `segment_analysis.csv` — customer segment KPIs by month
- `quarterly_summary.csv` — quarterly performance summary

---

## ▶️ How to Run

```bash
# 1. Set up the database
cd sql/
python setup_retail_database.py

# 2. Run the analysis and generate all outputs
cd ../python/
python analyse_retail.py
```

**Requirements:**
```
pandas
matplotlib
seaborn
sqlite3 (built-in)
```

---

## 💡 Key Business Concepts Demonstrated

- **Regional performance analysis** — revenue and margin by market tier
- **Product profitability** — gross margin by category and SKU
- **Customer segmentation** — Premium vs Mid-Market vs Budget behaviour
- **Seasonality analysis** — monthly and quarterly revenue trends
- **Average order value** — segment-level purchasing patterns
- **YTD product ranking** — top performer identification

---

## 🛠 Tools & Technologies

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![SQL](https://img.shields.io/badge/SQL-SQLite-lightgrey)
![matplotlib](https://img.shields.io/badge/matplotlib-charts-orange)
![seaborn](https://img.shields.io/badge/seaborn-heatmap-teal)
![PowerBI](https://img.shields.io/badge/Power%20BI-ready-yellow)

---

## 👤 Author

**Shree Hari Stalin**
MSc Global Business Management (Finance & Analytics) — ESSCA School of Management, Paris
[LinkedIn](https://www.linkedin.com/in/shreehari-stalin) | [Portfolio](https://shreehari-stalin-0bt7fv5.gamma.site/)
