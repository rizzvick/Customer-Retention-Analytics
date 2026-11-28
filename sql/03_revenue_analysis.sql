-- 03_revenue_analysis.sql
-- Business question answered: "What revenue is at risk?" (Section 2, Q4) —
-- feeds the Revenue Analytics Power BI page.

-- Q4.1: Total monthly revenue currently at risk from already-churned customers.
SELECT
    ROUND(SUM(monthlycharges), 2) AS churned_monthly_revenue_lost,
    ROUND(100.0 * SUM(monthlycharges) / (SELECT SUM(monthlycharges) FROM customers), 2) AS pct_of_total_revenue
FROM customers
WHERE churn = 'Yes';

-- Q4.2: Revenue concentration — what share of total revenue comes from the
-- top 20% of customers by monthly charges?
WITH ranked AS (
    SELECT
        monthlycharges,
        NTILE(5) OVER (ORDER BY monthlycharges DESC) AS quintile
    FROM customers
)
SELECT
    ROUND(SUM(CASE WHEN quintile = 1 THEN monthlycharges ELSE 0 END), 2) AS top_20pct_revenue,
    ROUND(SUM(monthlycharges), 2) AS total_revenue,
    ROUND(100.0 * SUM(CASE WHEN quintile = 1 THEN monthlycharges ELSE 0 END) / SUM(monthlycharges), 2) AS pct_from_top_20
FROM ranked;

-- Q4.3: Revenue at risk by contract type (currently churned customers only).
SELECT
    contract,
    COUNT(*) AS churned_customers,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue_lost
FROM customers
WHERE churn = 'Yes'
GROUP BY contract
ORDER BY monthly_revenue_lost DESC;

-- Q4.4: Revenue at risk by payment method (currently churned customers only).
SELECT
    paymentmethod,
    COUNT(*) AS churned_customers,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue_lost
FROM customers
WHERE churn = 'Yes'
GROUP BY paymentmethod
ORDER BY monthly_revenue_lost DESC;

-- Q4.5: Annualized revenue exposure from currently churned customers
-- (monthly charges x 12, as a projection of lost recurring revenue).
SELECT
    ROUND(SUM(monthlycharges) * 12, 2) AS annualized_revenue_lost
FROM customers
WHERE churn = 'Yes';

-- Q4.6: Payment-method revenue patterns — average and total revenue by method.
SELECT
    paymentmethod,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(SUM(monthlycharges), 2) AS total_monthly_revenue
FROM customers
GROUP BY paymentmethod
ORDER BY total_monthly_revenue DESC;

-- Q4.7: Revenue at risk by internet service type (currently churned customers).
SELECT
    internetservice,
    COUNT(*) AS churned_customers,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue_lost
FROM customers
WHERE churn = 'Yes'
GROUP BY internetservice
ORDER BY monthly_revenue_lost DESC;

-- Q4.8: Revenue at risk by tenure bucket (early-tenure exposure check).
SELECT
    CASE
        WHEN tenure <= 12 THEN '0-12 months'
        WHEN tenure <= 24 THEN '13-24 months'
        WHEN tenure <= 48 THEN '25-48 months'
        ELSE '49+ months'
    END AS tenure_bucket,
    COUNT(*) AS churned_customers,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue_lost
FROM customers
WHERE churn = 'Yes'
GROUP BY tenure_bucket
ORDER BY MIN(tenure);

-- Q4.9: Revenue retained vs. lost — overall split for the executive summary.
SELECT
    churn,
    COUNT(*) AS customer_count,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue,
    ROUND(100.0 * SUM(monthlycharges) / (SELECT SUM(monthlycharges) FROM customers), 2) AS pct_of_total_revenue
FROM customers
GROUP BY churn;

-- Q4.10: Top 10 highest-revenue churned customers (for account-level follow-up).
SELECT
    customerid,
    contract,
    paymentmethod,
    tenure,
    monthlycharges,
    totalcharges
FROM customers
WHERE churn = 'Yes'
ORDER BY monthlycharges DESC
LIMIT 10;
