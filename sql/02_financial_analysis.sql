
USE sales_financial_reporting;

-- ============================================
-- PROJECT: AUTOMATED SALES & FINANCIAL REPORTING
-- REPORTING PERIOD: JAN - DEC 2025
-- CURRENCY: INR
-- DATA SOURCE: SYNTHETIC
-- ============================================


-- 01. EXECUTIVE FINANCIAL KPIs

CREATE OR REPLACE VIEW vw_executive_kpis AS
SELECT
    COUNT(*) AS total_transactions,
    SUM(quantity) AS total_units_sold,
    SUM(gross_sales) AS gross_sales,
    SUM(discount_amount) AS total_discounts,
    SUM(net_revenue) AS net_revenue,
    SUM(total_cost) AS total_cost,
    SUM(gross_profit) AS gross_profit,
    ROUND(
        SUM(gross_profit) /
        NULLIF(SUM(net_revenue), 0) * 100, 2
    ) AS gross_profit_margin_pct,
    ROUND(AVG(net_revenue), 2) AS avg_transaction_value
FROM sales_transactions;


-- 02. MONTHLY FINANCIAL PERFORMANCE

CREATE OR REPLACE VIEW vw_monthly_performance AS
WITH monthly AS (
    SELECT
        DATE_FORMAT(transaction_date, '%Y-%m') AS month,
        COUNT(*) AS transactions,
        SUM(quantity) AS units_sold,
        SUM(net_revenue) AS revenue,
        SUM(total_cost) AS total_cost,
        SUM(gross_profit) AS gross_profit
    FROM sales_transactions
    GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
)
SELECT
    *,
    ROUND(
        gross_profit / NULLIF(revenue, 0) * 100, 2
    ) AS profit_margin_pct,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(
            LAG(revenue) OVER (ORDER BY month), 0
        ) * 100, 2
    ) AS mom_growth_pct
FROM monthly;


-- 03. BUDGET VS ACTUAL VARIANCE

CREATE OR REPLACE VIEW vw_budget_variance AS
WITH actuals AS (
    SELECT
        YEAR(transaction_date) AS year,
        MONTH(transaction_date) AS month,
        region,
        SUM(net_revenue) AS actual_revenue,
        SUM(gross_profit) AS actual_profit
    FROM sales_transactions
    GROUP BY
        YEAR(transaction_date),
        MONTH(transaction_date),
        region
)
SELECT
    b.year,
    b.month,
    b.region,
    b.budget_revenue,
    COALESCE(a.actual_revenue, 0) AS actual_revenue,

    COALESCE(a.actual_revenue, 0)
        - b.budget_revenue AS revenue_variance,

    ROUND(
        (COALESCE(a.actual_revenue, 0) - b.budget_revenue)
        / NULLIF(b.budget_revenue, 0) * 100, 2
    ) AS revenue_variance_pct,

    ROUND(
        COALESCE(a.actual_revenue, 0)
        / NULLIF(b.budget_revenue, 0) * 100, 2
    ) AS revenue_achievement_pct,

    b.budget_profit,
    COALESCE(a.actual_profit, 0) AS actual_profit,

    COALESCE(a.actual_profit, 0)
        - b.budget_profit AS profit_variance,

    ROUND(
        (COALESCE(a.actual_profit, 0) - b.budget_profit)
        / NULLIF(b.budget_profit, 0) * 100, 2
    ) AS profit_variance_pct,

    CASE
        WHEN COALESCE(a.actual_revenue, 0)
            >= b.budget_revenue
        THEN 'Target Achieved'
        ELSE 'Below Target'
    END AS performance_status

FROM monthly_budgets b
LEFT JOIN actuals a
    ON b.year = a.year
    AND b.month = a.month
    AND b.region = a.region;


-- 04. REGIONAL PERFORMANCE

CREATE OR REPLACE VIEW vw_regional_performance AS
WITH regional AS (
    SELECT
        region,
        COUNT(*) AS transactions,
        SUM(quantity) AS units_sold,
        SUM(net_revenue) AS actual_revenue,
        SUM(gross_profit) AS actual_profit
    FROM sales_transactions
    WHERE YEAR(transaction_date) = 2025
    GROUP BY region
),
budgets AS (
    SELECT
        region,
        SUM(budget_revenue) AS budget_revenue,
        SUM(budget_profit) AS budget_profit
    FROM monthly_budgets
    WHERE year = 2025
    GROUP BY region
)
SELECT
    r.*,
    b.budget_revenue,
    b.budget_profit,

    r.actual_revenue
        - b.budget_revenue AS revenue_variance,

    r.actual_profit
        - b.budget_profit AS profit_variance,

    ROUND(
        r.actual_revenue /
        NULLIF(b.budget_revenue, 0) * 100, 2
    ) AS target_achievement_pct,

    ROUND(
        r.actual_profit /
        NULLIF(r.actual_revenue, 0) * 100, 2
    ) AS profit_margin_pct,

    RANK() OVER (
        ORDER BY r.actual_revenue DESC
    ) AS revenue_rank

FROM regional r
JOIN budgets b ON r.region = b.region;


-- 05. PRODUCT CATEGORY PROFITABILITY

CREATE OR REPLACE VIEW vw_category_performance AS
SELECT
    p.category,
    COUNT(DISTINCT p.product_id) AS total_products,
    COUNT(*) AS transactions,
    SUM(s.quantity) AS units_sold,
    SUM(s.gross_sales) AS gross_sales,
    SUM(s.discount_amount) AS total_discounts,
    SUM(s.net_revenue) AS net_revenue,
    SUM(s.total_cost) AS total_cost,
    SUM(s.gross_profit) AS gross_profit,

    ROUND(
        SUM(s.gross_profit) /
        NULLIF(SUM(s.net_revenue), 0) * 100, 2
    ) AS profit_margin_pct,

    ROUND(
        SUM(s.net_revenue) /
        NULLIF(
            SUM(SUM(s.net_revenue)) OVER (), 0
        ) * 100, 2
    ) AS revenue_contribution_pct,

    RANK() OVER (
        ORDER BY SUM(s.gross_profit) DESC
    ) AS profitability_rank

FROM sales_transactions s
JOIN products p
    ON s.product_id = p.product_id
GROUP BY p.category;


-- 06. SALES CHANNEL PERFORMANCE

CREATE OR REPLACE VIEW vw_channel_performance AS
SELECT
    sales_channel,
    COUNT(*) AS transactions,
    SUM(quantity) AS units_sold,
    SUM(gross_sales) AS gross_sales,
    SUM(discount_amount) AS total_discounts,
    SUM(net_revenue) AS net_revenue,
    SUM(total_cost) AS total_cost,
    SUM(gross_profit) AS gross_profit,

    ROUND(
        AVG(net_revenue), 2
    ) AS avg_transaction_value,

    ROUND(
        SUM(gross_profit) /
        NULLIF(SUM(net_revenue), 0) * 100, 2
    ) AS profit_margin_pct,

    ROUND(
        SUM(net_revenue) /
        NULLIF(
            SUM(SUM(net_revenue)) OVER (), 0
        ) * 100, 2
    ) AS revenue_contribution_pct,

    RANK() OVER (
        ORDER BY SUM(net_revenue) DESC
    ) AS channel_rank

FROM sales_transactions
GROUP BY sales_channel;


-- 07. SALES REPRESENTATIVE PERFORMANCE

CREATE OR REPLACE VIEW vw_sales_rep_performance AS
SELECT
    r.sales_rep_id,
    r.sales_rep_name,
    r.region,
    COUNT(*) AS transactions,
    SUM(s.quantity) AS units_sold,
    SUM(s.net_revenue) AS net_revenue,
    SUM(s.gross_profit) AS gross_profit,

    ROUND(
        SUM(s.gross_profit) /
        NULLIF(SUM(s.net_revenue), 0) * 100, 2
    ) AS profit_margin_pct,

    RANK() OVER (
        ORDER BY SUM(s.net_revenue) DESC
    ) AS overall_rank,

    RANK() OVER (
        PARTITION BY r.region
        ORDER BY SUM(s.net_revenue) DESC
    ) AS regional_rank

FROM sales_transactions s
JOIN sales_representatives r
    ON s.sales_rep_id = r.sales_rep_id
GROUP BY
    r.sales_rep_id,
    r.sales_rep_name,
    r.region;


-- 08. DISCOUNT IMPACT ANALYSIS

CREATE OR REPLACE VIEW vw_discount_analysis AS
SELECT
    discount_pct,
    COUNT(*) AS transactions,
    SUM(quantity) AS units_sold,
    SUM(gross_sales) AS gross_sales,
    SUM(discount_amount) AS total_discounts,
    SUM(net_revenue) AS net_revenue,
    SUM(gross_profit) AS gross_profit,

    ROUND(
        SUM(gross_profit) /
        NULLIF(SUM(net_revenue), 0) * 100, 2
    ) AS profit_margin_pct

FROM sales_transactions
GROUP BY discount_pct;


-- 09. QUARTERLY FINANCIAL PERFORMANCE

CREATE OR REPLACE VIEW vw_quarterly_performance AS
WITH quarterly AS (
    SELECT
        YEAR(transaction_date) AS year,
        QUARTER(transaction_date) AS quarter,
        COUNT(*) AS transactions,
        SUM(quantity) AS units_sold,
        SUM(net_revenue) AS net_revenue,
        SUM(total_cost) AS total_cost,
        SUM(gross_profit) AS gross_profit
    FROM sales_transactions
    GROUP BY
        YEAR(transaction_date),
        QUARTER(transaction_date)
)
SELECT
    *,
    ROUND(
        gross_profit /
        NULLIF(net_revenue, 0) * 100, 2
    ) AS profit_margin_pct,

    ROUND(
        (net_revenue -
            LAG(net_revenue) OVER (
                ORDER BY year, quarter
            ))
        / NULLIF(
            LAG(net_revenue) OVER (
                ORDER BY year, quarter
            ), 0
        ) * 100, 2
    ) AS qoq_growth_pct

FROM quarterly;


-- 10. PRODUCT PERFORMANCE

CREATE OR REPLACE VIEW vw_product_performance AS
SELECT
    p.product_id,
    p.product_name,
    p.category,
    COUNT(*) AS transactions,
    SUM(s.quantity) AS units_sold,
    SUM(s.net_revenue) AS net_revenue,
    SUM(s.total_cost) AS total_cost,
    SUM(s.gross_profit) AS gross_profit,

    ROUND(
        SUM(s.gross_profit) /
        NULLIF(SUM(s.net_revenue), 0) * 100, 2
    ) AS profit_margin_pct,

    RANK() OVER (
        ORDER BY SUM(s.gross_profit) DESC
    ) AS profitability_rank

FROM sales_transactions s
JOIN products p
    ON s.product_id = p.product_id
GROUP BY
    p.product_id,
    p.product_name,
    p.category;


-- 11. ANNUAL BUDGET ACHIEVEMENT

CREATE OR REPLACE VIEW vw_annual_budget_summary AS
SELECT
    year,
    SUM(budget_revenue) AS budget_revenue,
    SUM(actual_revenue) AS actual_revenue,
    SUM(revenue_variance) AS revenue_variance,

    ROUND(
        SUM(revenue_variance) /
        NULLIF(SUM(budget_revenue), 0) * 100, 2
    ) AS revenue_variance_pct,

    ROUND(
        SUM(actual_revenue) /
        NULLIF(SUM(budget_revenue), 0) * 100, 2
    ) AS revenue_achievement_pct,

    SUM(budget_profit) AS budget_profit,
    SUM(actual_profit) AS actual_profit,
    SUM(profit_variance) AS profit_variance,

    ROUND(
        SUM(actual_profit) /
        NULLIF(SUM(budget_profit), 0) * 100, 2
    ) AS profit_achievement_pct,

    SUM(
        CASE WHEN performance_status = 'Target Achieved'
        THEN 1 ELSE 0 END
    ) AS targets_achieved,

    SUM(
        CASE WHEN performance_status = 'Below Target'
        THEN 1 ELSE 0 END
    ) AS targets_missed

FROM vw_budget_variance
GROUP BY year;


-- 12. DASHBOARD DATASET

CREATE OR REPLACE VIEW vw_dashboard_data AS
SELECT
    s.transaction_id,
    s.transaction_date,
    YEAR(s.transaction_date) AS year,
    MONTH(s.transaction_date) AS month,
    QUARTER(s.transaction_date) AS quarter,
    DATE_FORMAT(s.transaction_date, '%Y-%m') AS 'year_month',
    s.region,
    s.sales_channel,
    p.product_id,
    p.product_name,
    p.category,
    r.sales_rep_id,
    r.sales_rep_name,
    s.quantity,
    s.unit_price,
    s.unit_cost,
    s.discount_pct,
    s.gross_sales,
    s.discount_amount,
    s.net_revenue,
    s.total_cost,
    s.gross_profit,

    ROUND(
        s.gross_profit /
        NULLIF(s.net_revenue, 0) * 100, 2
    ) AS profit_margin_pct

FROM sales_transactions s
JOIN products p
    ON s.product_id = p.product_id
JOIN sales_representatives r
    ON s.sales_rep_id = r.sales_rep_id;


-- ============================================
-- EXECUTE ALL BUSINESS REPORTS
-- ============================================

SELECT * FROM vw_executive_kpis;

SELECT * FROM vw_monthly_performance
ORDER BY month;

SELECT * FROM vw_budget_variance
ORDER BY year, month, region;

SELECT * FROM vw_regional_performance
ORDER BY revenue_rank;

SELECT * FROM vw_category_performance
ORDER BY profitability_rank;

SELECT * FROM vw_channel_performance
ORDER BY channel_rank;

SELECT * FROM vw_sales_rep_performance
ORDER BY overall_rank;

SELECT * FROM vw_discount_analysis
ORDER BY discount_pct;

SELECT * FROM vw_quarterly_performance
ORDER BY year, quarter;

SELECT * FROM vw_product_performance
ORDER BY profitability_rank;

SELECT * FROM vw_annual_budget_summary;

SELECT * FROM vw_dashboard_data
LIMIT 10;


-- ============================================
-- VERIFY ALL REPORTING VIEWS
-- ============================================

SHOW FULL TABLES
WHERE Table_type = 'VIEW';
