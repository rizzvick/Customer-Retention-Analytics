-- 02_segmentation.sql
-- Business question answered: "Which customers are highest value?" (Section 2,
-- Q2) — feeds the Customer Intelligence Power BI page.

-- Q2.1: Segment customers into tenure buckets and show count/revenue per bucket.
SELECT
    CASE
        WHEN tenure <= 12 THEN '0-12 months'
        WHEN tenure <= 24 THEN '13-24 months'
        WHEN tenure <= 48 THEN '25-48 months'
        ELSE '49+ months'
    END AS tenure_bucket,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(SUM(totalcharges), 2) AS total_lifetime_revenue
FROM customers
GROUP BY tenure_bucket
ORDER BY MIN(tenure);

-- Q2.2: Segment customers into value tiers based on monthly charges quartiles.
WITH ranked AS (
    SELECT
        customerid,
        monthlycharges,
        NTILE(4) OVER (ORDER BY monthlycharges) AS charge_quartile
    FROM customers
)
SELECT
    CASE charge_quartile
        WHEN 1 THEN 'Low value (Q1)'
        WHEN 2 THEN 'Mid-low value (Q2)'
        WHEN 3 THEN 'Mid-high value (Q3)'
        WHEN 4 THEN 'High value (Q4)'
    END AS value_tier,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges
FROM ranked
GROUP BY charge_quartile
ORDER BY charge_quartile;

-- Q2.3: Segment by contract type and service bundle size (count of add-on
-- services subscribed).
SELECT
    contract,
    (
        (CASE WHEN onlinesecurity = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN onlinebackup = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN deviceprotection = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN techsupport = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN streamingtv = 'Yes' THEN 1 ELSE 0 END) +
        (CASE WHEN streamingmovies = 'Yes' THEN 1 ELSE 0 END)
    ) AS addon_count,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges
FROM customers
GROUP BY contract, addon_count
ORDER BY contract, addon_count;

-- Q2.4: High-value cohort definition — long tenure AND high monthly charges.
SELECT
    COUNT(*) AS high_value_customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue_from_cohort
FROM customers
WHERE tenure >= 24 AND monthlycharges >= (SELECT AVG(monthlycharges) FROM customers);

-- Q2.5: Low-value cohort definition — short tenure AND low monthly charges.
SELECT
    COUNT(*) AS low_value_customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
WHERE tenure < 12 AND monthlycharges < (SELECT AVG(monthlycharges) FROM customers);

-- Q2.6: Segment by demographic cut — senior citizen status and dependents.
SELECT
    CASE WHEN seniorcitizen = 1 THEN 'Senior' ELSE 'Non-Senior' END AS senior_status,
    dependents,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(100.0 * SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY senior_status, dependents;

-- Q2.7: Segment by internet service type and streaming add-on adoption.
SELECT
    internetservice,
    streamingtv,
    streamingmovies,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges
FROM customers
WHERE internetservice != 'No'
GROUP BY internetservice, streamingtv, streamingmovies
ORDER BY internetservice, customer_count DESC;

-- Q2.8: Rank contract types by average customer lifetime revenue (TotalCharges).
SELECT
    contract,
    COUNT(*) AS customer_count,
    ROUND(AVG(totalcharges), 2) AS avg_lifetime_revenue,
    RANK() OVER (ORDER BY AVG(totalcharges) DESC) AS value_rank
FROM customers
GROUP BY contract;

-- Q2.9: Multiple-lines adoption vs. single-line customers, by value tier.
SELECT
    multiplelines,
    COUNT(*) AS customer_count,
    ROUND(AVG(monthlycharges), 2) AS avg_monthly_charges,
    ROUND(AVG(tenure), 1) AS avg_tenure
FROM customers
GROUP BY multiplelines;

-- Q2.10: Partner + Dependents combined segment, revenue contribution.
SELECT
    partner,
    dependents,
    COUNT(*) AS customer_count,
    ROUND(SUM(monthlycharges), 2) AS monthly_revenue,
    ROUND(100.0 * SUM(monthlycharges) / (SELECT SUM(monthlycharges) FROM customers), 2) AS pct_of_total_revenue
FROM customers
GROUP BY partner, dependents
ORDER BY monthly_revenue DESC;
