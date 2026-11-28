# Enterprise Customer Intelligence & Decision Intelligence Platform

A consulting-quality analytics portfolio project built on the IBM Telco
Customer Churn dataset, demonstrating end-to-end analytics capability — SQL,
Python, Machine Learning, and Power BI — organized around business
decision-making rather than technical exercises.

## Project Objective

Answer five business questions for a hypothetical telecom management team:

1. Why are customers churning?
2. Which customers are highest value?
3. Which customers are highest risk?
4. What revenue is at risk?
5. What actions should management take?

Every technical artifact (query, model, dashboard page) traces back to one of
these questions. See `docs/business_recommendations.md` for the answers, each
cited to its supporting artifact.

## Headline Findings

- Overall churn rate: **26.5%** (7,043 customers)
- **Contract type** is the strongest churn driver: 42.7% (month-to-month) vs.
  2.8% (two-year)
- **Payment method** is the second-strongest: electronic check churns at
  45.3% vs. ~15-19% for automatic methods
- Churn is **front-loaded** in early tenure (18.0 vs. 37.6 months average)
- Churned customers are **higher-value** on average ($74.44 vs. $61.27
  monthly), so churn's revenue impact outpaces its headcount impact
- Best model: **Logistic Regression** (ROC-AUC 0.842), scoring every
  customer into High/Medium/Low risk tiers that validate cleanly against
  actual outcomes (67.2% / 34.6% / 8.4% observed churn rate by tier)
- **1,496 customers** are High risk, representing **$120,369/month**
  ($1.68M annualized) in revenue exposure

## Technology Stack

| Layer | Tools |
|---|---|
| Language | Python 3.x |
| Python libraries | pandas, numpy, matplotlib, scikit-learn |
| Database / analytics queries | SQLite |
| BI / dashboards | Power BI |
| Version control | GitHub |
| Documentation | Markdown |

No Spark, Docker, Airflow, cloud deployment, deep learning, or MLOps tooling.

## Repository Structure

```
telco-customer-intelligence/
├── data/
│   ├── raw/                     # original, untouched source CSV
│   └── processed/                # cleaned, modeling-ready, scored, SQLite db
├── src/
│   ├── data_cleaning.py
│   ├── eda.py
│   ├── feature_engineering.py
│   ├── train_models.py
│   ├── scoring.py
│   └── export_for_powerbi.py
├── sql/
│   ├── 01_kpis.sql
│   ├── 02_segmentation.sql
│   ├── 03_revenue_analysis.sql
│   └── 04_churn_queries.sql
├── models/
│   ├── logistic_regression.pkl
│   ├── random_forest.pkl
│   └── best_model.txt
├── outputs/
│   ├── figures/                  # EDA charts
│   └── powerbi_exports/          # CSVs feeding Power BI
├── powerbi/
│   └── README.md                 # .pbix not included — see docs/decisions.md
├── docs/
│   ├── data_dictionary.md
│   ├── methodology.md
│   ├── business_recommendations.md
│   ├── decisions.md
│   └── powerbi_build_guide.md
├── README.md
└── requirements.txt
```

## How to Reproduce

```bash
pip install -r requirements.txt

python src/data_cleaning.py         # -> data/processed/telco_cleaned.csv
python src/eda.py                   # -> outputs/figures/*.png
python src/feature_engineering.py   # -> data/processed/telco_modeling_ready.csv
python src/train_models.py          # -> models/*.pkl, updates docs/methodology.md
python src/scoring.py               # -> data/processed/telco_risk_scores.csv
python src/export_for_powerbi.py    # -> outputs/powerbi_exports/*.csv
```

For the SQL layer, load the cleaned CSV into a local SQLite database and run
the four `.sql` files in `sql/`:

```bash
python -c "
import sqlite3, pandas as pd
df = pd.read_csv('data/processed/telco_cleaned.csv')
conn = sqlite3.connect('data/processed/telco.db')
df.to_sql('customers', conn, if_exists='replace', index=False)
"
sqlite3 data/processed/telco.db < sql/01_kpis.sql
```

## Power BI Dashboard

### Power BI Dashboard

The interactive Power BI dashboard is included in the repository.

**File:** `powerbi/telco_dashboard.pbix`

Download the file and open it using Microsoft Power BI Desktop.

## Status

All 9 milestones complete except the manual Power BI Desktop build step
(exports and build guide are ready; the `.pbix` itself requires opening
Power BI Desktop locally).

## Dashboard Screenshots

The following screenshots showcase the Power BI dashboard and key insights from the Customer Retention Analytics project.

### 1. Customer Retention Dashboard

![Customer Retention Dashboard](powerbi/Screenshot%202026-08-01%20004411.png)

### 2. Customer Churn Analysis

![Customer Churn Analysis](powerbi/Screenshot%202026-08-01%20004426.png)

### 3. Customer Segmentation

![Customer Segmentation](powerbi/Screenshot%202026-08-01%20004439.png)

### 4. Revenue and Risk Analysis

![Revenue and Risk Analysis](powerbi/Screenshot%202026-08-01%20004532.png)

### 5. Business Insights

![Business Insights](powerbi/Screenshot%202026-08-01%20004542.png)

## Key Docs

- [Data Dictionary](docs/data_dictionary.md)
- [Methodology](docs/methodology.md)
- [Business Recommendations](docs/business_recommendations.md)
- [Decisions Log](docs/decisions.md)
- [Power BI Build Guide](docs/powerbi_build_guide.md)
