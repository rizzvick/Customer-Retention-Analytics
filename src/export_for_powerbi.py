"""
export_for_powerbi.py

Produces flat, Power-BI-ready CSVs into outputs/powerbi_exports/, per
FINAL_PROJECT_SPECIFICATION.md Section 9: "Data source: flat CSV exports...
no live database connection required."

Three files are produced:
1. customer_level_export.csv — one row per customer, human-readable category
   labels (not one-hot/encoded), joined with churn probability and risk tier
   from scoring.py. This is the primary table backing all five dashboard
   pages.
2. kpi_summary.csv — single-row headline metrics for the Executive Overview
   page, precomputed here so the page doesn't require complex DAX measures.
3. feature_importance.csv — combined Logistic Regression + Random Forest
   importances for the Churn Analytics page's driver visualization.
"""

from __future__ import annotations

from pathlib import Path
import pickle

import pandas as pd

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
CLEANED_DATA_PATH = Path("data/processed/telco_cleaned.csv")
RISK_SCORES_PATH = Path("data/processed/telco_risk_scores.csv")
MODELING_DATA_PATH = Path("data/processed/telco_modeling_ready.csv")
MODELS_DIR = Path("models")
EXPORT_DIR = Path("outputs/powerbi_exports")

TENURE_BUCKET_BINS = [-1, 12, 24, 48, 200]
TENURE_BUCKET_LABELS = ["0-12 months", "13-24 months", "25-48 months", "49+ months"]


def build_customer_level_export(
    cleaned_path: Path = CLEANED_DATA_PATH,
    risk_scores_path: Path = RISK_SCORES_PATH,
) -> pd.DataFrame:
    """
    Join the cleaned (human-readable) dataset with churn risk scores.

    Args:
        cleaned_path: Path to the cleaned dataset (readable category labels).
        risk_scores_path: Path to the risk scores CSV from scoring.py.

    Returns:
        Flat DataFrame: one row per customer, readable fields, risk score
        and tier, plus a tenure bucket segment for slicing in Power BI.
    """
    df = pd.read_csv(cleaned_path)
    scores = pd.read_csv(risk_scores_path)[["customerID", "ChurnProbability", "RiskTier"]]

    merged = df.merge(scores, on="customerID", how="left")
    merged["TenureBucket"] = pd.cut(
        merged["tenure"], bins=TENURE_BUCKET_BINS, labels=TENURE_BUCKET_LABELS
    )
    merged["AnnualizedRevenueAtRisk"] = merged["MonthlyCharges"] * 12 * merged["ChurnProbability"]
    return merged


def build_kpi_summary(customer_export: pd.DataFrame) -> pd.DataFrame:
    """
    Compute single-row headline KPIs for the Executive Overview page.

    Args:
        customer_export: The flat customer-level export DataFrame.

    Returns:
        Single-row DataFrame of headline metrics.
    """
    churn_rate = customer_export["Churn"].eq("Yes").mean() * 100
    total_customers = len(customer_export)
    total_monthly_revenue = customer_export["MonthlyCharges"].sum()
    churned_monthly_revenue = customer_export.loc[
        customer_export["Churn"] == "Yes", "MonthlyCharges"
    ].sum()
    high_risk_count = customer_export["RiskTier"].eq("High").sum()
    high_risk_monthly_revenue = customer_export.loc[
        customer_export["RiskTier"] == "High", "MonthlyCharges"
    ].sum()

    return pd.DataFrame(
        [
            {
                "TotalCustomers": total_customers,
                "ChurnRatePct": round(churn_rate, 2),
                "TotalMonthlyRevenue": round(total_monthly_revenue, 2),
                "ChurnedCustomersMonthlyRevenue": round(churned_monthly_revenue, 2),
                "HighRiskCustomerCount": int(high_risk_count),
                "HighRiskMonthlyRevenue": round(high_risk_monthly_revenue, 2),
                "AnnualizedRevenueAtRisk": round(
                    customer_export["AnnualizedRevenueAtRisk"].sum(), 2
                ),
            }
        ]
    )


def build_feature_importance_export(models_dir: Path = MODELS_DIR) -> pd.DataFrame:
    """
    Build a combined feature importance table from both saved models.

    Args:
        models_dir: Directory containing the saved .pkl models.

    Returns:
        DataFrame with columns ['feature', 'logistic_regression_coefficient',
        'random_forest_importance'], sorted by Random Forest importance.
    """
    with open(models_dir / "logistic_regression.pkl", "rb") as f:
        lr_bundle = pickle.load(f)
    with open(models_dir / "random_forest.pkl", "rb") as f:
        rf_bundle = pickle.load(f)

    lr_df = pd.DataFrame(
        {
            "feature": lr_bundle["feature_names"],
            "logistic_regression_coefficient": lr_bundle["model"].coef_[0],
        }
    )
    rf_df = pd.DataFrame(
        {
            "feature": rf_bundle["feature_names"],
            "random_forest_importance": rf_bundle["model"].feature_importances_,
        }
    )
    combined = lr_df.merge(rf_df, on="feature")
    return combined.sort_values("random_forest_importance", ascending=False)


def main() -> None:
    """Build and write all three Power BI export CSVs."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    customer_export = build_customer_level_export()
    customer_export.to_csv(EXPORT_DIR / "customer_level_export.csv", index=False)
    print(f"Wrote {len(customer_export)} rows to customer_level_export.csv")

    kpi_summary = build_kpi_summary(customer_export)
    kpi_summary.to_csv(EXPORT_DIR / "kpi_summary.csv", index=False)
    print("Wrote kpi_summary.csv:")
    print(kpi_summary.to_string(index=False))

    feature_importance = build_feature_importance_export()
    feature_importance.to_csv(EXPORT_DIR / "feature_importance.csv", index=False)
    print(f"Wrote {len(feature_importance)} rows to feature_importance.csv")


if __name__ == "__main__":
    main()
