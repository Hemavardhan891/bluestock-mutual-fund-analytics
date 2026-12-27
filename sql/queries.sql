
-- =====================================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- DAY 2: SQL ANALYTICAL QUERIES
-- =====================================================


-- QUERY 1: Top 5 Mutual Fund Schemes by AUM

SELECT
    scheme_name,
    fund_house,
    aum_crore
FROM fact_performance
ORDER BY aum_crore DESC
LIMIT 5;


-- QUERY 2: Average NAV per Month

SELECT
    strftime('%Y-%m', nav_date) AS month,
    ROUND(AVG(nav), 2) AS average_nav
FROM fact_nav
GROUP BY strftime('%Y-%m', nav_date)
ORDER BY month;


-- QUERY 3: Monthly SIP Inflows and YoY Growth

SELECT
    strftime('%Y-%m', month) AS month,
    sip_inflow_crore,
    yoy_growth_pct
FROM fact_monthly_sip
ORDER BY month;


-- QUERY 4: Investor Transactions by State

SELECT
    state,
    COUNT(*) AS transaction_count,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY transaction_count DESC;


-- QUERY 5: Mutual Funds with Expense Ratio Below 1%

SELECT
    scheme_name,
    fund_house,
    expense_ratio_pct
FROM fact_performance
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- QUERY 6: Transaction Analysis by Transaction Type

SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;


-- QUERY 7: Latest AUM by Fund House

WITH latest_date AS (
    SELECT MAX(aum_date) AS max_date
    FROM fact_aum
)
SELECT
    a.fund_house,
    a.aum_crore,
    a.aum_lakh_crore,
    a.num_schemes,
    a.aum_date
FROM fact_aum a
JOIN latest_date l
    ON a.aum_date = l.max_date
ORDER BY a.aum_crore DESC
LIMIT 10;


-- QUERY 8: Top 10 Mutual Funds by Sharpe Ratio

SELECT
    scheme_name,
    fund_house,
    category,
    sharpe_ratio,
    risk_grade
FROM fact_performance
WHERE sharpe_ratio IS NOT NULL
ORDER BY sharpe_ratio DESC
LIMIT 10;


-- QUERY 9: Investor Demographics by Age Group

SELECT
    age_group,
    COUNT(DISTINCT investor_id) AS unique_investors,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_transaction_amount
FROM fact_transactions
GROUP BY age_group
ORDER BY unique_investors DESC;


-- QUERY 10: Average Portfolio Allocation by Sector

SELECT
    sector,
    COUNT(DISTINCT amfi_code) AS number_of_funds,
    ROUND(AVG(weight_pct), 2) AS average_weight_pct,
    ROUND(AVG(market_value_cr), 2) AS average_market_value_cr,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM fact_portfolio_holdings
GROUP BY sector
ORDER BY average_weight_pct DESC;


-- =====================================================
-- END OF SQL QUERIES
-- =====================================================
