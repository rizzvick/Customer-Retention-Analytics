# Business Recommendations

Prioritized by revenue impact and ease of implementation. Each recommendation
cites the specific SQL query, ML output, or Power BI visual that supports it.

## 1. Launch a contract migration incentive (Month-to-month → 1/2-year)

**Evidence:** Month-to-month customers churn at 42.7% vs. 11.3% (one-year)
and 2.8% (two-year) — `sql/04_churn_queries.sql` Q1.1, corroborated by
`outputs/figures/churn_rate_by_contract.png` and the Logistic Regression
coefficient table in `docs/methodology.md` (Contract_Month-to-month is the
largest positive coefficient after tenure/charges).

**Action:** Offer a modest discount or service credit for month-to-month
customers who convert to a one- or two-year contract. Even partial
conversion meaningfully reduces churn exposure given the 15x rate gap
between tiers.

**Priority:** High — largest single lever in the dataset, low
implementation complexity (pricing/offer change, no product build required).

## 2. Reduce friction in electronic check payments

**Evidence:** Electronic check payers churn at 45.3% vs. 15-19% for the
other three payment methods — `sql/04_churn_queries.sql` Q1.2 and
`outputs/figures/churn_rate_by_payment_method.png`.

**Action:** Proactively prompt electronic-check customers to switch to
automatic bank transfer or credit card, e.g. via a one-click enrollment
incentive at billing time. The pattern suggests manual payment engagement
correlates with lower commitment, not necessarily the payment method's cost
itself, so the goal is shifting behavior toward "set and forget."

**Priority:** High — second-largest driver, and a payment-method change is
typically a low-cost customer-support/product intervention.

## 3. Build a first-90-days onboarding and engagement program

**Evidence:** Churned customers average 18.0 months of tenure vs. 37.6 for
retained customers, and the tenure distribution
(`outputs/figures/tenure_distribution_by_churn.png`) shows churn is
front-loaded in the earliest months — `sql/04_churn_queries.sql` Q1.3
confirms churn rate is highest in the 0-12 month tenure bucket.

**Action:** Introduce a structured onboarding touchpoint sequence (welcome
call, 30/60/90-day check-ins) targeted specifically at customers in their
first year, since this is where the largest share of churn risk
concentrates.

**Priority:** Medium — high potential impact but requires a new
operational process rather than a pricing/product tweak.

## 4. Investigate fiber optic service quality and pricing

**Evidence:** Fiber optic customers churn at 41.9% vs. 19.0% (DSL) and 7.4%
(no internet) — `sql/04_churn_queries.sql` Q1.6 and
`outputs/figures/churn_rate_by_internet_service.png`. The Random Forest
feature importance table (`docs/methodology.md`) also ranks
`InternetService_Fiber optic` among the top drivers.

**Action:** Audit fiber service quality (outage rates, support ticket
volume) and pricing relative to competitors in the affected markets, since
premium-tier customers churning at nearly 6x the no-internet baseline
suggests either a price-to-value gap or a service reliability issue rather
than pure churn-proneness of "internet users" in general.

**Priority:** Medium — requires operational/competitive data this
project doesn't have access to, but the signal is strong enough to warrant
investigation.

## 5. Launch targeted retention outreach for the High risk tier

**Evidence:** 1,496 customers are scored High risk (`Churn` probability
>= 0.5) via the Logistic Regression model (`src/scoring.py`,
`data/processed/telco_risk_scores.csv`), representing $120,369.10 in
monthly revenue exposure and $1,678,588.06 annualized
(`outputs/powerbi_exports/kpi_summary.csv`). Model validation confirms these
tiers are meaningful in practice: High-tier customers actually churned at
67.2% historically, vs. 34.6% (Medium) and 8.4% (Low).

**Action:** Prioritize proactive retention outreach (account manager calls,
targeted discounts, service reviews) for the High tier first, given the
concentrated revenue exposure, then Medium tier as capacity allows.

**Priority:** High — this is the most revenue-efficient use of a limited
retention budget, since the model concentrates risk into a scored,
rank-ordered list rather than requiring blanket outreach.

## Summary of Revenue Impact

| Recommendation | Supporting Artifact | Estimated Impact |
|---|---|---|
| Contract migration incentive | `sql/04_churn_queries.sql` Q1.1 | Addresses the largest churn-rate gap (42.7% → 2.8%) |
| Reduce e-check friction | `sql/04_churn_queries.sql` Q1.2 | Addresses second-largest gap (45.3% → ~15-19%) |
| First-90-days onboarding | `outputs/figures/tenure_distribution_by_churn.png` | Targets front-loaded churn window |
| Fiber service/pricing review | `sql/04_churn_queries.sql` Q1.6 | Addresses premium-tier churn (41.9%) |
| High-risk tier outreach | `outputs/powerbi_exports/kpi_summary.csv` | $120,369.10/month ($1.68M annualized) revenue exposure directly addressable |
