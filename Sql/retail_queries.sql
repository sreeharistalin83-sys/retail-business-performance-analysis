-- ============================================================
-- retail_queries.sql
-- Analytical SQL views for Retail Business Performance Analysis
-- Author: Shree Hari Stalin
-- Project: Retail Business Performance Analysis
-- ============================================================


-- ── 1. Monthly Revenue Summary ────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS vw_monthly_revenue AS
SELECT
    year,
    month,
    ROUND(SUM(revenue), 2)                          AS total_revenue,
    ROUND(SUM(gross_profit), 2)                     AS total_gross_profit,
    ROUND(SUM(gross_profit) / SUM(revenue) * 100, 2) AS gross_margin_pct,
    SUM(quantity)                                   AS total_units_sold,
    COUNT(DISTINCT customer_id)                     AS unique_customers,
    COUNT(sale_id)                                  AS num_transactions,
    ROUND(SUM(revenue) / COUNT(DISTINCT customer_id), 2) AS revenue_per_customer
FROM fact_sales
GROUP BY year, month;


-- ── 2. Revenue by Region ──────────────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS vw_region_performance AS
SELECT
    r.region_name,
    r.market_tier,
    f.month,
    ROUND(SUM(f.revenue), 2)                             AS revenue,
    ROUND(SUM(f.gross_profit), 2)                        AS gross_profit,
    ROUND(SUM(f.gross_profit) / SUM(f.revenue) * 100, 2) AS margin_pct,
    COUNT(DISTINCT f.customer_id)                        AS unique_customers,
    SUM(f.quantity)                                      AS units_sold
FROM fact_sales f
JOIN dim_region r ON r.region_id = f.region_id
GROUP BY r.region_name, r.market_tier, f.month;


-- ── 3. Product Category Performance ──────────────────────────────────────────
CREATE VIEW IF NOT EXISTS vw_category_performance AS
SELECT
    p.category,
    f.month,
    ROUND(SUM(f.revenue), 2)                             AS revenue,
    ROUND(SUM(f.gross_profit), 2)                        AS gross_profit,
    ROUND(SUM(f.gross_profit) / SUM(f.revenue) * 100, 2) AS margin_pct,
    SUM(f.quantity)                                      AS units_sold,
    COUNT(DISTINCT f.customer_id)                        AS unique_customers
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.category, f.month;


-- ── 4. Top Products by Revenue (YTD) ─────────────────────────────────────────
CREATE VIEW IF NOT EXISTS vw_top_products AS
SELECT
    p.product_name,
    p.category,
    ROUND(SUM(f.revenue), 2)                             AS ytd_revenue,
    ROUND(SUM(f.gross_profit), 2)                        AS ytd_gross_profit,
    ROUND(SUM(f.gross_profit) / SUM(f.revenue) * 100, 2) AS margin_pct,
    SUM(f.quantity)                                      AS units_sold,
    COUNT(DISTINCT f.customer_id)                        AS unique_buyers
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
GROUP BY p.product_name, p.category
ORDER BY ytd_revenue DESC;


-- ── 5. Customer Segment Analysis ─────────────────────────────────────────────
CREATE VIEW IF NOT EXISTS vw_segment_analysis AS
SELECT
    c.segment,
    f.month,
    COUNT(DISTINCT f.customer_id)                        AS num_customers,
    ROUND(SUM(f.revenue), 2)                             AS revenue,
    ROUND(SUM(f.gross_profit), 2)                        AS gross_profit,
    ROUND(SUM(f.revenue) / COUNT(DISTINCT f.customer_id), 2) AS avg_revenue_per_customer,
    ROUND(SUM(f.revenue) / COUNT(f.sale_id), 2)          AS avg_order_value,
    COUNT(f.sale_id)                                     AS num_orders
FROM fact_sales f
JOIN dim_customer c ON c.customer_id = f.customer_id
GROUP BY c.segment, f.month;


-- ── 6. Quarterly Performance Summary ─────────────────────────────────────────
CREATE VIEW IF NOT EXISTS vw_quarterly_summary AS
SELECT
    quarter,
    ROUND(SUM(revenue), 2)                              AS revenue,
    ROUND(SUM(gross_profit), 2)                         AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(revenue) * 100, 2)    AS margin_pct,
    SUM(quantity)                                       AS units_sold,
    COUNT(DISTINCT customer_id)                         AS unique_customers,
    COUNT(sale_id)                                      AS transactions
FROM fact_sales
GROUP BY quarter;
