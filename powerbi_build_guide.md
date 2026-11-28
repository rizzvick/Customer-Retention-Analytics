# Power BI Dashboard — Build Guide

This guide accompanies `outputs/powerbi_exports/` and documents exactly how
to assemble `powerbi/telco_dashboard.pbix` in Power BI Desktop (see
`docs/decisions.md` for why this step is manual rather than generated).

## Data Source Setup

1. Open Power BI Desktop → **Get Data → Text/CSV**.
2. Import all three files from `outputs/powerbi_exports/`:
   - `customer_level_export.csv` — primary table, one row per customer
   - `kpi_summary.csv` — single-row headline metrics
   - `feature_importance.csv` — model driver coefficients/importances
3. No relationships need to be created — `kpi_summary` and
   `feature_importance` are standalone tables used only for their own
   visuals, not related to `customer_level_export`.

## Consistent Risk Tier Color Coding (apply everywhere)

Define once, reuse on every page (Format → Data colors, or a shared theme):

| Tier | Color |
|---|---|
| High | `#D9534F` (red) |
| Medium | `#F0AD4E` (amber) |
| Low | `#4A7FB5` (blue) |

## Page 1 — Executive Overview

**Answers:** "What's the big picture?"

- **Card visuals** (top row), all from `kpi_summary`:
  - `ChurnRatePct` — title: "Overall Churn Rate"
  - `TotalCustomers` — title: "Total Customers"
  - `TotalMonthlyRevenue` — title: "Monthly Recurring Revenue"
  - `AnnualizedRevenueAtRisk` — title: "Annualized Revenue at Risk"
- **Donut chart**: `RiskTier` distribution from `customer_level_export`
  (count of customerID by RiskTier), title: "Customer Base by Risk Tier"
- **Note/tooltip**: "Revenue at risk = each customer's monthly charge x 12 x
  their model-predicted churn probability, summed across the base."

## Page 2 — Customer Intelligence

**Answers:** "Who are our customers?"

- **Bar chart**: count of customers by `TenureBucket`, title: "Customer Base
  by Tenure Segment"
- **Bar chart**: average `MonthlyCharges` by `Contract`, title: "Revenue
  Concentration by Contract Type"
- **Stacked bar**: count of customers by `InternetService` and `Contract`,
  title: "Service and Contract Mix"
- **Table**: `gender`, `SeniorCitizen`, `Partner`, `Dependents` cross-tab
  with customer count, title: "Demographic Composition"

## Page 3 — Churn Analytics

**Answers:** "Why are customers churning?"

- **Bar chart**: `random_forest_importance` by `feature` (top 10, sorted
  descending) from `feature_importance`, title: "What Drives Churn — Feature
  Importance"
- **Bar chart**: churn rate (calculated measure: `DIVIDE(COUNTROWS(FILTER(
  customer_level_export, customer_level_export[Churn]="Yes")),
  COUNTROWS(customer_level_export))`) by `Contract`, title: "Churn Rate by
  Contract Type"
- **Bar chart**: same churn rate measure by `PaymentMethod`, title: "Churn
  Rate by Payment Method"
- **Note/tooltip**: "Feature importance reflects each factor's contribution
  after controlling for all others simultaneously (multivariate), not a
  simple correlation."

## Page 4 — Revenue Analytics

**Answers:** "What revenue is at risk?"

- **Card visuals**: `HighRiskMonthlyRevenue` and `HighRiskCustomerCount` from
  `kpi_summary`
- **Bar chart**: sum of `MonthlyCharges` by `RiskTier` (colored per the
  scheme above), title: "Revenue Exposure by Risk Tier"
- **Bar chart**: sum of `AnnualizedRevenueAtRisk` by `Contract`, title:
  "Annualized Revenue at Risk by Contract Type"
- **Scatter plot**: `tenure` (x) vs. `MonthlyCharges` (y), colored by
  `RiskTier`, title: "Revenue at Risk — Tenure vs. Monthly Charges"
- **Note/tooltip**: "Risk tiers: High = model probability >= 0.5, Medium =
  0.25-0.49, Low = <0.25 (see docs/methodology.md for model details)."

## Page 5 — Business Recommendations

**Answers:** "What actions should management take?"

- Narrative text box page (no complex visuals) summarizing prioritized
  actions from `docs/business_recommendations.md`, each linked back to the
  supporting metric/visual on the prior four pages.
- Optionally embed 1-2 small supporting card visuals per recommendation
  (e.g. the specific revenue-at-risk figure a recommendation cites).

## Reproducing This Dashboard

Re-running `python src/export_for_powerbi.py` regenerates all three CSVs
from the latest cleaned data, model scores, and feature importances. Power
BI's **Refresh** button will pull in the updated CSVs without needing to
rebuild any visuals, as long as column names are unchanged.
