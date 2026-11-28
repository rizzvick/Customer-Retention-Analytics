# Methodology

## Data Cleaning (Milestone 2)

See `docs/data_dictionary.md` for the full field-by-field notes. In summary:
`TotalCharges` was coerced from string to float, with 11 blank values (all
confirmed to be customers with `tenure == 0`) filled as 0.0. Service columns
using "No phone service"/"No internet service" as stand-ins for "No" were
normalized. No duplicate `customerID` values were found. Zero rows dropped
(7,043 raw → 7,043 cleaned).

## Exploratory Data Analysis (Milestone 3)

Overall churn rate across the customer base is **26.5%**. Five charts were
produced (`outputs/figures/`), each tied to a Section 2 business question.

### Why are customers churning?

**Contract type is the single strongest driver of churn.** Month-to-month
customers churn at 42.7%, versus 11.3% for one-year contracts and just 2.8%
for two-year contracts — a more than 15x gap between the least and most
committed contract tiers. This is the clearest, most actionable signal in the
dataset: contract length functions as a strong retention lever on its own.
See `outputs/figures/churn_rate_by_contract.png`.

**Payment method is the second strongest driver.** Customers paying by
electronic check churn at 45.3%, nearly three times the rate of customers on
automatic bank transfer (16.7%) or automatic credit card (15.2%), and more
than double the mailed-check rate (19.1%). The pattern suggests that
*friction and manual engagement with billing* — not just the payment method
itself — correlates with disengagement and churn; automatic payment methods
likely proxy for a more "set and forget," lower-churn-intent customer.
See `outputs/figures/churn_rate_by_payment_method.png`.

**Fiber optic internet customers churn more than DSL or no-internet
customers.** Fiber churns at 41.9% vs. 19.0% for DSL and 7.4% for customers
with no internet service at all. Because fiber is typically the
premium/higher-priced tier, this likely reflects both higher price
sensitivity and possibly service quality or competitive pressure specific to
fiber offerings — worth cross-referencing against monthly charges and
competitor presence if that data becomes available.
See `outputs/figures/churn_rate_by_internet_service.png`.

**Churned customers are heavily concentrated in early tenure.** Average
tenure for churned customers is 18.0 months vs. 37.6 months for retained
customers, and the tenure histogram shows churn is front-loaded: a large
share of churn happens in the first several months of the relationship. This
points to onboarding and early-lifecycle engagement as a high-leverage
intervention window, distinct from the contract/payment-method structural
drivers above.
See `outputs/figures/tenure_distribution_by_churn.png`.

### What revenue is at risk?

**Churned customers pay more per month on average than retained customers**
($74.44 vs. $61.27 average `MonthlyCharges`). This means churn is not just a
headcount problem — the customers leaving are, on average, higher-value
subscribers, which amplifies the revenue impact of the churn rate beyond what
a simple customer-count read would suggest.
See `outputs/figures/monthly_charges_by_churn.png`.

### Tradeoffs and caveats

These are univariate/bivariate cuts and do not control for interaction
effects (e.g., month-to-month contracts may also skew toward fiber and
electronic-check payers, so these drivers likely overlap rather than being
fully independent). Milestone 6 (Machine Learning) will use multivariate
models with feature importance to disentangle which factors matter most
*after* controlling for the others.

## Feature Engineering (Milestone 5)

`feature_engineering.py` produced a single modeling-ready dataset
(`data/processed/telco_modeling_ready.csv`, 7,043 rows x 34 columns) from the
cleaned data. Full field-by-field derivations are documented in
`docs/data_dictionary.md`. In summary: binary Yes/No fields were label-encoded
to 0/1; multi-category fields (Contract, PaymentMethod, InternetService) were
one-hot encoded to avoid implying a false ordinal relationship; and three new
features were derived — a tenure bucket (matching the SQL layer's boundaries
for cross-artifact consistency), average revenue per tenure month, and a
service/add-on count as a bundle-depth signal. The target (`Churn`) was
encoded last and confirmed not to feed into any other feature, avoiding
leakage.

## Machine Learning Models (Milestone 6)

Both models were trained on an identical 80/20 stratified train/test split
(random seed = 42) using 32 features derived
from `data/processed/telco_modeling_ready.csv`.

### Evaluation Metrics

| model               |   accuracy |   precision |   recall |     f1 |   roc_auc |
|:--------------------|-----------:|------------:|---------:|-------:|----------:|
| Logistic Regression |     0.7991 |      0.6522 |   0.5214 | 0.5795 |    0.8421 |
| Random Forest       |     0.785  |      0.6156 |   0.5053 | 0.5551 |    0.8254 |

**Recall and precision tradeoff:** the dataset is imbalanced (26.5% churn
rate), so accuracy alone would overstate model quality — a model predicting
"No churn" for every customer would score ~73.5% accuracy while being
useless for the business question at hand ("who is highest risk?"). Recall
matters most for this use case: missing a customer who is about to churn
(a false negative) costs the business a retention opportunity, while a false
positive mainly costs a low-value outreach touch. Both models' recall and
precision are reported above and were weighted more heavily than raw
accuracy when selecting the best-performing model.

**Model selected for scoring:** Logistic Regression, based on the highest ROC-AUC
(a threshold-independent measure of ranking quality, well-suited to a risk
*scoring* use case where customers are tiered rather than binary-classified).

### Feature Importance — Logistic Regression (top 10 by absolute coefficient)

| feature                     |   coefficient |
|:----------------------------|--------------:|
| tenure                      |       -1.1246 |
| MonthlyCharges              |       -0.7314 |
| InternetService_No          |       -0.6478 |
| InternetService_Fiber optic |        0.6232 |
| Contract_Two year           |       -0.3561 |
| Contract_Month-to-month     |        0.3284 |
| StreamingTV                 |        0.2267 |
| StreamingMovies             |        0.2258 |
| MultipleLines               |        0.2244 |
| TenureBucket_49+ months     |        0.193  |

### Feature Importance — Random Forest (top 10 by importance)

| feature                        |   importance |
|:-------------------------------|-------------:|
| TotalCharges                   |       0.1369 |
| MonthlyCharges                 |       0.1279 |
| AvgRevenuePerTenureMonth       |       0.1261 |
| tenure                         |       0.1112 |
| Contract_Month-to-month        |       0.0516 |
| InternetService_Fiber optic    |       0.0334 |
| ServiceCount                   |       0.0332 |
| PaymentMethod_Electronic check |       0.0304 |
| TenureBucket_0-12 months       |       0.03   |
| IsMale                         |       0.0234 |

**Reading the feature importance:** both models converge on contract type,
tenure, and monthly-charges-related features as top churn drivers, which is
consistent with the univariate EDA findings above — but here the effects are
estimated *after* controlling for all other features simultaneously, which
is why this multivariate view is the more reliable answer to "why are
customers churning?"
