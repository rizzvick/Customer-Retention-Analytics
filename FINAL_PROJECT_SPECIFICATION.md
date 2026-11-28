# FINAL_PROJECT_SPECIFICATION.md

# Enterprise Customer Intelligence & Decision Intelligence Platform

**Status:** Single source of truth for implementation
**Audience:** Implementing engineer (Claude, working milestone by milestone)

---

## 1. Executive Summary

This project is a consulting-quality analytics portfolio piece built on the IBM Telco Customer Churn dataset. It demonstrates end-to-end analytics capability — SQL, Python, Machine Learning, and Power BI — organized around business decision-making rather than technical exercises.

The platform answers five business questions for a hypothetical telecom management team: why customers churn, who the highest-value and highest-risk customers are, how much revenue is at stake, and what actions leadership should take. Every technical artifact (query, model, dashboard) must trace back to one of these questions.

The build is intentionally scoped to be achievable by one person, fully reproducible from a GitHub repository, and free of infrastructure overhead (no cloud, containers, or orchestration).

---

## 2. Business Problem

Telecom providers lose recurring revenue when customers churn. Leadership needs to know:

1. **Why are customers churning?** — root causes and behavioral/contractual drivers.
2. **Which customers are highest value?** — revenue concentration and tenure/spend segments.
3. **Which customers are highest risk?** — churn probability scoring.
4. **What revenue is at risk?** — dollar exposure from high-risk segments.
5. **What actions should management take?** — prioritized, data-backed recommendations.

All later sections (SQL, ML, Power BI) exist to answer these five questions. Business framing precedes technical implementation in every deliverable.

---

## 3. Dataset Overview

- **Source:** IBM Telco Customer Churn dataset (public, ~7,043 rows, one row per customer).
- **Key fields:** demographics (gender, senior citizen, partner, dependents), account info (tenure, contract type, payment method, paperless billing), services subscribed (phone, internet, streaming, security add-ons), charges (monthly, total), and the churn label.
- **Grain:** one row = one customer, current snapshot (not time-series).
- **Known data issues to handle:** `TotalCharges` stored as string with blank values for new customers; categorical fields with inconsistent "No internet/phone service" labels that should be normalized to "No"; potential duplicate customer IDs (verify, do not assume).
- **Target variable:** `Churn` (Yes/No) — binary classification target for ML.

---

## 4. Technology Stack

Fixed. Do not introduce alternatives unless a genuine blocker exists (document any deviation in `docs/decisions.md`).

| Layer | Tools |
|---|---|
| Language | Python 3.x |
| Python libraries | pandas, numpy, matplotlib, scikit-learn |
| Database / analytics queries | SQL (SQLite as local engine unless specified otherwise) |
| BI / dashboards | Power BI |
| Version control | GitHub |
| Documentation | Markdown |

**Explicitly excluded:** Spark, Docker, Airflow, cloud deployment, deep learning, MLOps tooling. Prioritize clarity, business value, and maintainability over technical sophistication.

---

## 5. Repository Structure

```
telco-customer-intelligence/
├── data/
│   ├── raw/                # original, untouched source CSV
│   └── processed/          # cleaned/feature-engineered outputs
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
│   └── random_forest.pkl
├── outputs/
│   ├── figures/             # EDA and evaluation charts
│   └── powerbi_exports/     # CSV/tables feeding Power BI
├── powerbi/
│   └── telco_dashboard.pbix
├── docs/
│   ├── data_dictionary.md
│   ├── methodology.md
│   ├── business_recommendations.md
│   └── decisions.md
├── README.md
└── requirements.txt
```

**File responsibility rule:** each `src/*.py` module has one responsibility (cleaning, EDA, features, training, scoring, export). No module should mix responsibilities — this keeps the pipeline debuggable and portfolio-readable.

---

## 6. Python Architecture

**Pipeline order:** `data_cleaning.py` → `eda.py` → `feature_engineering.py` → `train_models.py` → `scoring.py` → `export_for_powerbi.py`.

- **data_cleaning.py**
  - Load raw CSV, fix `TotalCharges` type, normalize service-label variants ("No internet service" → "No"), handle nulls, validate no duplicate customer IDs, write to `data/processed/`.
- **eda.py**
  - Univariate/bivariate analysis of churn drivers (contract type, tenure, monthly charges, payment method).
  - Save charts to `outputs/figures/`. Every chart must tie to a business question from Section 2.
- **feature_engineering.py**
  - Encode categoricals, derive tenure buckets, average revenue per tenure month, service-count features.
  - Output a single modeling-ready dataset to `data/processed/`.
- **train_models.py**
  - Train Logistic Regression and Random Forest on the same train/test split.
  - Evaluate with accuracy, precision, recall, F1, ROC-AUC; save comparison to `docs/methodology.md`.
  - Extract feature importance (coefficients for LR, importances for RF).
  - Persist models to `models/`.
- **scoring.py**
  - Apply the best-performing model to the full customer base to produce a per-customer churn risk score and risk tier (High/Medium/Low).
- **export_for_powerbi.py**
  - Produce flat, Power-BI-ready CSVs (customer-level table with scores, segments, and revenue fields) into `outputs/powerbi_exports/`.

**Coding standards:**
- PEP 8 formatting; type hints on all function signatures.
- Every function has a docstring stating purpose, inputs, outputs.
- No notebook-only logic for final pipeline — notebooks (if used) are for exploration only; production logic lives in `src/*.py`.
- Config values (file paths, random seed, test split ratio) centralized in a single constants block or `config.py`, not hardcoded inline.
- Reproducibility: fixed random seed for all train/test splits and model training.

---

## 7. SQL Architecture

- **Engine:** SQLite (or equivalent local relational engine) loading the cleaned dataset as a table.
- **Volume:** 30–40 business-focused queries across four files.
- **01_kpis.sql** — overall churn rate, average tenure, average monthly/total revenue, revenue by contract type.
- **02_segmentation.sql** — customer segments by tenure, contract, service bundle, and demographic cuts; high-value vs. low-value cohorts.
- **03_revenue_analysis.sql** — revenue concentration, revenue at risk (churned/high-risk customers × monthly charges), payment-method revenue patterns.
- **04_churn_queries.sql** — churn rate by contract type, payment method, tenure bucket, service add-ons; cohort comparisons.

**SQL standards:**
- Every query preceded by a one-line comment stating the business question it answers.
- Use CTEs over nested subqueries for readability.
- Consistent naming: snake_case for all aliases and derived columns.
- No query should exist without a clear link back to Section 2's five questions.

---

## 8. Machine Learning Plan

- **Models:** Logistic Regression (interpretable baseline) and Random Forest (performance benchmark). No deep learning.
- **Target:** binary churn classification.
- **Evaluation:** train/test split (e.g., 80/20, stratified on churn), compare via accuracy, precision, recall, F1, ROC-AUC. Recall and precision matter more than raw accuracy given class imbalance — document this tradeoff in `docs/methodology.md`.
- **Feature importance:** required output for both models; used directly to support the "why are customers churning" business question.
- **Customer risk scoring:** every customer gets a churn probability and a risk tier (High/Medium/Low), exported for Power BI and referenced in business recommendations.
- **No MLOps:** no experiment tracking platforms, no deployment services — model artifacts are saved locally as `.pkl` files and reproduced via `train_models.py`.

---

## 9. Power BI Plan

Five report pages, each mapped to a business question:

1. **Executive Overview** — headline KPIs (churn rate, total revenue, revenue at risk, customer count) → answers "what's the big picture."
2. **Customer Intelligence** — segmentation by value, tenure, demographics → answers "who are our customers."
3. **Churn Analytics** — churn drivers, churn rate by segment, feature-importance visualization → answers "why are customers churning."
4. **Revenue Analytics** — revenue concentration, revenue at risk by risk tier → answers "what revenue is at risk."
5. **Business Recommendations** — narrative page summarizing prioritized actions, linked to supporting metrics from prior pages.

**Data source:** flat CSV exports from `outputs/powerbi_exports/` (from `export_for_powerbi.py`) — no live database connection required.

**Standards:** consistent color encoding for risk tiers across all pages; every visual has a title stating the business insight, not just the metric name; page-level tooltips/notes explaining methodology where non-obvious (e.g., how risk tiers are defined).

---

## 10. Documentation

Required files under `docs/`:

- **data_dictionary.md** — every field: name, type, description, source/derivation.
- **methodology.md** — cleaning decisions, feature engineering logic, model selection rationale, evaluation results and tradeoffs.
- **business_recommendations.md** — prioritized, evidence-backed actions for management, each citing the SQL/ML/Power BI artifact that supports it.
- **decisions.md** — log of any deviation from this specification (e.g., a technology substitution) with justification.

**README.md** (repo root) must include: project objective, business questions, technology stack, repository structure summary, how to reproduce the pipeline end-to-end, and links to the dashboard and key docs.

**Standard:** documentation is written for a non-technical stakeholder to understand the business value, and for a technical reviewer to reproduce the work.

---

## 11. Deliverables

- Professional, well-organized GitHub repository matching Section 5's structure.
- Production-quality, documented Python pipeline (Section 6).
- SQL portfolio of 30–40 business queries (Section 7).
- Two trained, evaluated ML models with risk scoring (Section 8).
- Five-page Power BI dashboard (Section 9).
- Complete documentation set (Section 10), including business recommendations.

---

## 12. Milestone-Based Implementation Plan

Implement in order. Do not begin a milestone until the previous one's completion criteria are met.

### Milestone 1 — Repository Setup
- **Objective:** Establish reproducible project skeleton.
- **Deliverables:** folder structure (Section 5), `requirements.txt`, initial `README.md`, empty stub files for each `src/` module.
- **Completion criteria:** repository structure matches Section 5 exactly; `pip install -r requirements.txt` succeeds cleanly.

### Milestone 2 — Data Ingestion & Cleaning
- **Objective:** Produce a trustworthy, analysis-ready dataset.
- **Deliverables:** `data_cleaning.py`; cleaned dataset in `data/processed/`; entries in `data_dictionary.md`.
- **Completion criteria:** no nulls/type errors remain in `TotalCharges`; all categorical variants normalized; row count reconciled against raw file (documented if any rows dropped).

### Milestone 3 — Exploratory Data Analysis
- **Objective:** Surface churn drivers and validate business assumptions.
- **Deliverables:** `eda.py`; charts in `outputs/figures/`; summary of findings in `methodology.md`.
- **Completion criteria:** each chart explicitly answers a Section 2 business question; findings summarized in prose, not just chart dumps.

### Milestone 4 — SQL Analytics
- **Objective:** Build the SQL portfolio for KPIs, segmentation, and revenue analysis.
- **Deliverables:** four `.sql` files (Section 7) with 30–40 total queries.
- **Completion criteria:** every query runs against the cleaned dataset without error; every query has a business-question comment; outputs sanity-checked against EDA findings.

### Milestone 5 — Feature Engineering
- **Objective:** Prepare a modeling-ready dataset.
- **Deliverables:** `feature_engineering.py`; final feature set documented in `data_dictionary.md`.
- **Completion criteria:** all categoricals encoded; no leakage of the target into features; output dataset shape and schema documented.

### Milestone 6 — Machine Learning Models
- **Objective:** Train, evaluate, and select churn models; produce risk scores.
- **Deliverables:** `train_models.py`, `scoring.py`; saved `.pkl` models; evaluation metrics and feature importance in `methodology.md`.
- **Completion criteria:** both models trained on identical split; metrics table complete (accuracy, precision, recall, F1, ROC-AUC); every customer has a risk score and tier.

### Milestone 7 — Power BI Dashboards
- **Objective:** Deliver executive-facing visual analytics.
- **Deliverables:** `export_for_powerbi.py`; CSVs in `outputs/powerbi_exports/`; `telco_dashboard.pbix` with all five pages (Section 9).
- **Completion criteria:** all five pages built, each answering its designated business question; visuals consistent in styling and risk-tier color coding.

### Milestone 8 — Documentation
- **Objective:** Make the project reproducible and business-legible.
- **Deliverables:** completed `data_dictionary.md`, `methodology.md`, `business_recommendations.md`, `decisions.md`; finalized `README.md`.
- **Completion criteria:** a new reader can reproduce the pipeline from README alone; recommendations each cite supporting evidence.

### Milestone 9 — Final Review
- **Objective:** Confirm the repository is portfolio-ready and internally consistent.
- **Deliverables:** end-to-end run-through of the pipeline; cross-check that SQL, ML, and Power BI outputs agree with each other (e.g., churn rate consistent across all three).
- **Completion criteria:** no inconsistencies between artifacts; repository is clean (no stray files, no dead code); all five business questions from Section 2 are demonstrably answered somewhere in the deliverables.
