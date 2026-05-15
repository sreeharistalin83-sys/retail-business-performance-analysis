"""
setup_retail_database.py
------------------------
Generates synthetic retail sales data and loads into SQLite.
Simulates a realistic MNC retail operation across multiple regions,
product categories, and customer segments.

Author: Shree Hari Stalin
Project: Retail Business Performance Analysis
"""

import sqlite3
import pandas as pd
import random
from datetime import date, timedelta

# ── Config ─────────────────────────────────────────────────────────────────────
DB_PATH = "../data/retail.db"
random.seed(42)

REGIONS = ["North America", "Europe", "Asia Pacific", "Middle East & Africa", "Latin America"]

CATEGORIES = {
    "Electronics":    {"margin": 0.28, "avg_price": 420},
    "Apparel":        {"margin": 0.52, "avg_price": 85},
    "Home & Living":  {"margin": 0.44, "avg_price": 120},
    "Beauty":         {"margin": 0.62, "avg_price": 55},
    "Sports":         {"margin": 0.38, "avg_price": 95},
    "Food & Grocery": {"margin": 0.22, "avg_price": 35},
}

PRODUCTS = {
    "Electronics":    ["Wireless Headphones", "Smart Watch", "Bluetooth Speaker",
                       "Tablet", "Laptop Stand", "USB-C Hub"],
    "Apparel":        ["Running Shoes", "Casual Jacket", "Yoga Pants",
                       "Polo Shirt", "Winter Coat", "Sneakers"],
    "Home & Living":  ["Coffee Maker", "Air Purifier", "Scented Candle Set",
                       "Throw Pillow", "Storage Basket", "Wall Clock"],
    "Beauty":         ["Moisturiser SPF50", "Vitamin C Serum", "Hair Oil",
                       "Lip Balm Set", "Face Mask Pack", "Eye Cream"],
    "Sports":         ["Yoga Mat", "Resistance Bands", "Water Bottle",
                       "Foam Roller", "Jump Rope", "Gym Gloves"],
    "Food & Grocery": ["Protein Bars (12pk)", "Green Tea (50 bags)", "Olive Oil 1L",
                       "Mixed Nuts 500g", "Dark Chocolate 70%", "Oat Milk 1L"],
}

SEGMENTS = ["Premium", "Mid-Market", "Budget"]

SEGMENT_MULTIPLIER = {"Premium": 1.4, "Mid-Market": 1.0, "Budget": 0.7}

REGION_SEASONALITY = {
    "North America":       [0.85,0.80,0.90,0.95,1.00,1.05,0.90,0.95,1.10,1.15,1.30,1.50],
    "Europe":              [0.80,0.82,0.92,1.00,1.05,1.10,0.95,0.90,1.05,1.10,1.25,1.45],
    "Asia Pacific":        [1.30,0.85,0.90,0.95,1.00,0.95,1.00,1.05,1.10,1.05,1.10,1.20],
    "Middle East & Africa":[0.90,0.90,0.85,0.80,0.70,0.70,0.75,0.80,0.95,1.00,1.10,1.25],
    "Latin America":       [0.85,0.90,0.95,1.00,1.05,0.90,0.85,0.90,1.00,1.05,1.20,1.40],
}

YEAR = 2024
NUM_CUSTOMERS = 2000


# ── Build tables ───────────────────────────────────────────────────────────────
def build_tables(conn):
    conn.executescript("""
        DROP TABLE IF EXISTS dim_product;
        DROP TABLE IF EXISTS dim_customer;
        DROP TABLE IF EXISTS dim_region;
        DROP TABLE IF EXISTS fact_sales;

        CREATE TABLE dim_region (
            region_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            region_name TEXT,
            market_tier TEXT
        );

        CREATE TABLE dim_product (
            product_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name     TEXT,
            category         TEXT,
            unit_cost        REAL,
            unit_price       REAL,
            gross_margin_pct REAL
        );

        CREATE TABLE dim_customer (
            customer_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name    TEXT,
            segment          TEXT,
            region_id        INTEGER REFERENCES dim_region(region_id),
            acquisition_date TEXT
        );

        CREATE TABLE fact_sales (
            sale_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_date    TEXT,
            year         INTEGER,
            month        INTEGER,
            quarter      INTEGER,
            customer_id  INTEGER REFERENCES dim_customer(customer_id),
            product_id   INTEGER REFERENCES dim_product(product_id),
            region_id    INTEGER REFERENCES dim_region(region_id),
            quantity     INTEGER,
            unit_price   REAL,
            revenue      REAL,
            cogs         REAL,
            gross_profit REAL
        );
    """)
    conn.commit()


def populate_regions(conn):
    tiers = {"North America":"Tier 1","Europe":"Tier 1",
             "Asia Pacific":"Tier 2","Middle East & Africa":"Tier 3","Latin America":"Tier 2"}
    for r, t in tiers.items():
        conn.execute("INSERT INTO dim_region (region_name, market_tier) VALUES (?,?)", (r, t))
    conn.commit()


def populate_products(conn):
    for cat, info in CATEGORIES.items():
        for pname in PRODUCTS[cat]:
            price = round(info["avg_price"] * random.uniform(0.8, 1.2), 2)
            cost  = round(price * (1 - info["margin"]), 2)
            conn.execute(
                "INSERT INTO dim_product (product_name, category, unit_cost, unit_price, gross_margin_pct) VALUES (?,?,?,?,?)",
                (pname, cat, cost, price, info["margin"])
            )
    conn.commit()


def populate_customers(conn):
    region_ids = [r[0] for r in conn.execute("SELECT region_id FROM dim_region").fetchall()]
    first_names = ["Alex","Sarah","James","Priya","Carlos","Emma","David","Fatima",
                   "Lucas","Mei","Omar","Anna","Raj","Sofia","Thomas","Yuki"]
    last_names  = ["Smith","Johnson","Garcia","Patel","Kim","Müller","Dubois","Santos",
                   "Rossi","Chen","Ahmed","Johansson","Okafor","Nguyen","Kowalski","Tanaka"]
    start = date(2021, 1, 1)
    for i in range(NUM_CUSTOMERS):
        name    = f"{random.choice(first_names)} {random.choice(last_names)}"
        seg     = random.choices(SEGMENTS, weights=[0.20, 0.55, 0.25])[0]
        reg_id  = random.choice(region_ids)
        acq     = start + timedelta(days=random.randint(0, 900))
        conn.execute(
            "INSERT INTO dim_customer (customer_name, segment, region_id, acquisition_date) VALUES (?,?,?,?)",
            (name, seg, reg_id, acq.isoformat())
        )
    conn.commit()


def populate_sales(conn):
    customers = conn.execute("SELECT customer_id, segment, region_id FROM dim_customer").fetchall()
    products  = conn.execute("SELECT product_id, unit_price, unit_cost, category FROM dim_product").fetchall()
    region_names = {r[0]: r[1] for r in conn.execute("SELECT region_id, region_name FROM dim_region")}

    rows = []
    for month in range(1, 13):
        num_txns = random.randint(1800, 2400)
        for _ in range(num_txns):
            cust    = random.choice(customers)
            prod    = random.choice(products)
            cust_id, seg, reg_id = cust
            prod_id, base_price, cost, cat = prod

            # Apply seasonality and segment multiplier
            season  = REGION_SEASONALITY[region_names[reg_id]][month - 1]
            seg_mul = SEGMENT_MULTIPLIER[seg]
            price   = round(base_price * seg_mul * random.uniform(0.95, 1.05), 2)
            qty     = random.choices([1,2,3,4,5], weights=[0.50,0.25,0.13,0.08,0.04])[0]
            qty     = max(1, int(qty * season))
            revenue = round(price * qty, 2)
            cogs    = round(cost * qty, 2)
            gp      = round(revenue - cogs, 2)

            day     = random.randint(1, 28)
            sale_dt = date(YEAR, month, day)
            qtr     = (month - 1) // 3 + 1

            rows.append((sale_dt.isoformat(), YEAR, month, qtr,
                         cust_id, prod_id, reg_id, qty, price, revenue, cogs, gp))

    conn.executemany("""
        INSERT INTO fact_sales
        (sale_date,year,month,quarter,customer_id,product_id,region_id,
         quantity,unit_price,revenue,cogs,gross_profit)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)
    conn.commit()
    return len(rows)


def verify(conn):
    tables = ["dim_region","dim_product","dim_customer","fact_sales"]
    print("\n── Database verification ──────────────────────")
    for t in tables:
        n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t:<25} {n:>6} rows")
    print("───────────────────────────────────────────────\n")


if __name__ == "__main__":
    import os
    os.makedirs("../data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    print("🏗  Building tables...")
    build_tables(conn)
    print("🌍  Populating regions...")
    populate_regions(conn)
    print("📦  Populating products...")
    populate_products(conn)
    print("👥  Populating customers...")
    populate_customers(conn)
    print("💳  Generating sales transactions...")
    n = populate_sales(conn)
    verify(conn)
    conn.close()
    print(f"✅  Database created: {DB_PATH}  ({n:,} sales transactions)")
