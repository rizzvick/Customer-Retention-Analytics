-- 04_churn_queries.sql
-- Business question answered: "Why are customers churning?" (Section 2, Q1) —
-- feeds the Churn Analytics Power BI page. Findings here should reconcile
-- with outputs/figures/ charts from Milestone 3 (see docs/methodology.md).

-- Q1.1: Churn rate by contract type.
SELECT
    contract,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY contract
ORDER BY churn_rate_pct DESC;

-- Q1.2: Churn rate by payment method.
SELECT
    paymentmethod,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY paymentmethod
ORDER BY churn_rate_pct DESC;

-- Q1.3: Churn rate by tenure bucket.
SELECT
    CASE
        WHEN tenure <= 12 THEN '0-12 months'
        WHEN tenure <= 24 THEN '13-24 months'
        WHEN tenure <= 48 THEN '25-48 months'
        ELSE '49+ months'
    END AS tenure_bucket,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY tenure_bucket
ORDER BY MIN(tenure);

-- Q1.4: Churn rate by service add-ons (online security).
SELECT
    onlinesecurity,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY onlinesecurity;

-- Q1.5: Churn rate by service add-ons (tech support).
SELECT
    techsupport,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY techsupport;

-- Q1.6: Churn rate by internet service type.
SELECT
    internetservice,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY internetservice
ORDER BY churn_rate_pct DESC;

-- Q1.7: Churn rate by number of add-on services subscribed (bundle depth).
SELECT
    (
        (CASE WHEN onlinesecurity = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN onlinebackup = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN deviceprotection = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN techsupport = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN streamingtv = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN streamingmovies = 'Yes' THEN 1 ELSE 0 END)
    ) AS addon_count,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY addon_count
ORDER BY addon_count;

-- Q1.8: Churn rate by paperless billing status.
SELECT
    paperlessbilling,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY paperlessbilling;

-- Q1.9: Cohort comparison — churn rate for customers with vs. without a
-- partner and/or dependents (family-status stability effect).
SELECT
    partner,
    dependents,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY partner, dependents
ORDER BY churn_rate_pct DESC;

-- Q1.10: Churn rate by senior citizen status.
SELECT
    CASE WHEN seniorcitizen = 1 THEN 'Senior' ELSE 'Non-Senior' END AS senior_status,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY senior_status;

-- Q1.11: Compound cohort — month-to-month AND electronic check (the two
-- strongest individual drivers), to check for compounding risk.
SELECT
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
WHERE contract = 'Month-to-month' AND paymentmethod = 'Electronic check';

-- Q1.12: Churn rate by multiple-lines status.
SELECT
    multiplelines,
    COUNT(*) AS customer_count,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY multiplelines;

-- Q1.13: Average tenure and monthly charges for churned vs. retained
-- customers (reconciles with Milestone 3 EDA findings).
SELECT
    churn,
    ROUND(AVG(tenure), 1) AS avg_tenure,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges
FROM customers
GROUP BY churn;
