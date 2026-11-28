-- 01_kpis.sql
-- Business questions answered: "What's the big picture?" (overall churn rate,
-- revenue, tenure) — feeds the Executive Overview Power BI page and supports
-- Section 2, Q1-Q4.

-- Q1.1: What is the overall customer churn rate?
SELECT
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct,
    COUNT(*) AS total_customers
FROM customers;

-- Q1.2: What is the average customer tenure, overall and split by churn status?
SELECT
    churn,
    ROUND(AVG(tenure), 1) AS avg_tenure_months,
    COUNT(*) AS customer_count
FROM customers
GROUP BY churn;

-- Q1.3: What is the average monthly and total revenue per customer?
SELECT
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(AVG(totalcharges), 2) AS avg_total_charges,
    ROUND(SUM(monthlycharges), 2) AS total_monthly_revenue_run_rate
FROM customers;

-- Q1.4: How is revenue distributed across contract types?
SELECT
    contract,
    COUNT(*) AS customer_count,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue,
    ROUND(100.0 * SUM(monthlycharges) / (SELECT SUM(monthlycharges) FROM customers), 2) AS pct_of_total_revenue
FROM customers
GROUP BY contract
ORDER BY monthly_revenue DESC;

-- Q1.5: What is the overall gender and senior-citizen composition of the base?
SELECT
    gender,
    CASE WHEN seniorcitizen = 1 THEN 'Senior' ELSE 'Non-Senior' END AS senior_status,
    COUNT(*) AS customer_count
FROM customers
GROUP BY gender, senior_status;

-- Q1.6: What share of customers have partners and/or dependents?
SELECT
    partner,
    dependents,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customers), 2) AS pct_of_base
FROM customers
GROUP BY partner, dependents;

-- Q1.7: What is the average monthly charge by internet service type?
SELECT
    internetservice,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges
FROM customers
GROUP BY internetservice
ORDER BY avg_monthly_charges DESC;

-- Q1.8: What proportion of customers use paperless billing, and how does
-- that relate to churn?
SELECT
    paperlessbilling,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY paperlessbilling;

-- Q1.9: What is the distribution of customers across payment methods?
SELECT
    paymentmethod,
    COUNT(*) AS customer_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customers), 2) AS pct_of_base
FROM customers
GROUP BY paymentmethod
ORDER BY customer_count DESC;

-- Q1.10: What is the median tenure and median monthly charge (using a window
-- function, since SQLite has no native MEDIAN aggregate)?
WITH ranked AS (
    SELECT
        tenure,
        monthlycharges,
        ROW_NUMBER() OVER (ORDER BY tenure) AS tenure_rn,
        ROW_NUMBER() OVER (ORDER BY monthlycharges) AS charges_rn,
        COUNT(*) OVER () AS n
    FROM customers
)
SELECT
    (SELECT AVG(tenure) FROM ranked WHERE tenure_rn IN ((n + 1) / 2, (n + 2) / 2)) AS median_tenure,
    (SELECT AVG(monthlycharges) FROM ranked WHERE charges_rn IN ((n + 1) / 2, (n + 2) / 2)) AS median_monthly_charges
FROM ranked
LIMIT 1;
