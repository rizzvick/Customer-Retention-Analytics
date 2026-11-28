# Data Dictionary

## Raw Fields (source: IBM Telco Customer Churn dataset)

| Field | Type | Description | Source / Derivation |
|---|---|---|---|
| customerID | string | Unique identifier for each customer. | Raw field. |
| gender | string (Male/Female) | Customer's gender. | Raw field. |
| SeniorCitizen | int (0/1) | Whether the customer is a senior citizen. | Raw field. |
| Partner | string (Yes/No) | Whether the customer has a partner. | Raw field. |
| Dependents | string (Yes/No) | Whether the customer has dependents. | Raw field. |
| tenure | int | Number of months the customer has stayed with the company. | Raw field. |
| PhoneService | string (Yes/No) | Whether the customer has phone service. | Raw field. |
| MultipleLines | string (Yes/No) | Whether the customer has multiple phone lines. | Raw field; original "No phone service" variant normalized to "No" in `data_cleaning.py`. |
| InternetService | string (DSL/Fiber optic/No) | Customer's internet service type. | Raw field. |
| OnlineSecurity | string (Yes/No) | Whether the customer has online security add-on. | Raw field; original "No internet service" variant normalized to "No". |
| OnlineBackup | string (Yes/No) | Whether the customer has online backup add-on. | Raw field; original "No internet service" variant normalized to "No". |
| DeviceProtection | string (Yes/No) | Whether the customer has device protection add-on. | Raw field; original "No internet service" variant normalized to "No". |
| TechSupport | string (Yes/No) | Whether the customer has tech support add-on. | Raw field; original "No internet service" variant normalized to "No". |
| StreamingTV | string (Yes/No) | Whether the customer has streaming TV add-on. | Raw field; original "No internet service" variant normalized to "No". |
| StreamingMovies | string (Yes/No) | Whether the customer has streaming movies add-on. | Raw field; original "No internet service" variant normalized to "No". |
| Contract | string (Month-to-month/One year/Two year) | Customer's contract term. | Raw field. |
| PaperlessBilling | string (Yes/No) | Whether the customer uses paperless billing. | Raw field. |
| PaymentMethod | string | Customer's payment method (Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic)). | Raw field. |
| MonthlyCharges | float | Amount charged to the customer monthly. | Raw field. |
| TotalCharges | float | Total amount charged to the customer over their tenure. | Raw field; originally stored as string with 11 blank values for customers with `tenure == 0`. Coerced to numeric in `data_cleaning.py`, blanks filled with 0.0 (no tenure → no accumulated charges yet). |
| Churn | string (Yes/No) | Whether the customer churned. Target variable for ML (Section 8). | Raw field. |

## Data Quality Notes (Milestone 2)

- **Row count:** 7,043 raw rows → 7,043 cleaned rows. 0 dropped.
- **Duplicate customerIDs:** none found (verified programmatically in `check_duplicate_customer_ids()`, not assumed).
- **TotalCharges blanks:** 11 rows, all with `tenure == 0`. Confirmed this is the only pattern producing blanks (any other pattern raises an error requiring manual review) before filling with 0.0.
- **Service variant labels:** "No phone service" (MultipleLines) and "No internet service" (OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies) normalized to "No" — these labels only existed because the customer lacked the prerequisite service, so are equivalent to "No" for the add-on itself.

## Engineered Features (Milestone 5, `feature_engineering.py`)

Output dataset: `data/processed/telco_modeling_ready.csv` — 7,043 rows, 34 columns
(33 features + `Churn` target; `customerID` retained as an identifier only,
excluded from the feature set passed to model training).

| Field | Type | Description / Derivation |
|---|---|---|
| IsMale | int (0/1) | Renamed/encoded from `gender` (1 = Male, 0 = Female). |
| SeniorCitizen | int (0/1) | Unchanged from raw field (already binary). |
| Partner, Dependents, PhoneService, MultipleLines, OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies, PaperlessBilling | int (0/1) | Label-encoded from Yes/No (1 = Yes, 0 = No). |
| tenure | int | Unchanged from raw field. |
| MonthlyCharges, TotalCharges | float | Unchanged from cleaned field. |
| Churn | int (0/1) | Target variable, label-encoded (1 = Yes, 0 = No). Encoded last and never used as an input to any other feature — see leakage note below. |
| TenureBucket_0-12 months / 13-24 months / 25-48 months / 49+ months | int (0/1) | One-hot encoded from a derived tenure bucket (same bucket boundaries as `sql/02_segmentation.sql`, for cross-layer consistency). |
| AvgRevenuePerTenureMonth | float | `TotalCharges / tenure`. For `tenure == 0` customers, `MonthlyCharges` is used instead (division by zero is undefined; MonthlyCharges is the best available per-month proxy for brand-new customers). |
| ServiceCount | int (0-6) | Count of add-on services subscribed (OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies), a bundle-depth signal. |
| Contract_Month-to-month / One year / Two year | int (0/1) | One-hot encoded from `Contract` (no ordinal relationship assumed). |
| PaymentMethod_* (4 columns) | int (0/1) | One-hot encoded from `PaymentMethod`. |
| InternetService_DSL / Fiber optic / No | int (0/1) | One-hot encoded from `InternetService`. |

**Target leakage check:** `Churn` is encoded last in the pipeline and is not
referenced by any feature-derivation function (`add_tenure_buckets`,
`add_revenue_per_tenure_month`, `add_service_count`, `encode_binary_columns`,
`one_hot_encode_columns` all operate only on non-target columns). Verified by
inspection of `engineer_features()` in `src/feature_engineering.py`.

**Schema:** 7,043 rows (no rows dropped from the cleaned dataset), 34 columns,
0 nulls. All columns are numeric except `customerID` (identifier, str).
