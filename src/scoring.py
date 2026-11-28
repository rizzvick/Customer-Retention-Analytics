"""
scoring.py

Applies the best-performing model (selected in train_models.py, recorded in
models/best_model.txt) to the full customer base, producing a per-customer
churn probability and risk tier (High/Medium/Low).

Business context (FINAL_PROJECT_SPECIFICATION.md, Section 8): this is the
direct answer to "Which customers are highest risk?" (Section 2, Q3), and
feeds both the revenue-at-risk analysis (Q4) and the Power BI dashboard
(Section 9) via export_for_powerbi.py.

Risk tier thresholds:
- High:   probability >= 0.5  (model's own decision boundary — more likely
          than not to churn)
- Medium: 0.25 <= probability < 0.5
- Low:    probability < 0.25

These thresholds are documented here and referenced in the Power BI page
notes (Section 9 standard: "how risk tiers are defined").
"""

from __future__ import annotations

from pathlib import Path
import pickle

import pandas as pd

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
MODELING_DATA_PATH = Path("data/processed/telco_modeling_ready.csv")
MODELS_DIR = Path("models")
BEST_MODEL_MARKER_PATH = MODELS_DIR / "best_model.txt"
SCORED_OUTPUT_PATH = Path("data/processed/telco_risk_scores.csv")

ID_COLUMN = "customerID"
TARGET_COLUMN = "Churn"

HIGH_RISK_THRESHOLD = 0.5
MEDIUM_RISK_THRESHOLD = 0.25


def load_modeling_data(path: Path = MODELING_DATA_PATH) -> pd.DataFrame:
    """
    Load the modeling-ready dataset produced by feature_engineering.py.

    Args:
        path: Path to the modeling-ready CSV.

    Returns:
        DataFrame of engineered customer features plus the Churn target.
    """
    return pd.read_csv(path)


def load_best_model(models_dir: Path = MODELS_DIR) -> tuple[object, object | None, list[str], str]:
    """
    Load whichever model was flagged as best-performing by train_models.py.

    Args:
        models_dir: Directory containing the saved .pkl models and the
            best_model.txt marker file.

    Returns:
        Tuple of (fitted model, fitted scaler or None, feature_names list,
        model display name).
    """
    with open(models_dir / "best_model.txt") as f:
        best_model_name = f.read().strip()

    if best_model_name == "Logistic Regression":
        with open(models_dir / "logistic_regression.pkl", "rb") as f:
            bundle = pickle.load(f)
        return bundle["model"], bundle["scaler"], bundle["feature_names"], best_model_name
    else:
        with open(models_dir / "random_forest.pkl", "rb") as f:
            bundle = pickle.load(f)
        return bundle["model"], None, bundle["feature_names"], best_model_name


def score_customers(
    df: pd.DataFrame,
    model: object,
    scaler: object | None,
    feature_names: list[str],
) -> pd.Series:
    """
    Produce a churn probability for every customer using the given model.

    Args:
        df: Modeling-ready DataFrame (must contain all feature_names columns).
        model: Fitted classifier with a predict_proba method.
        scaler: Fitted StandardScaler if the model requires scaled input
            (Logistic Regression), or None (Random Forest).
        feature_names: List of feature column names, in model input order.

    Returns:
        Series of churn probabilities (probability of Churn == 1), indexed
        the same as df.
    """
    X = df[feature_names]
    if scaler is not None:
        X = scaler.transform(X)
    probabilities = model.predict_proba(X)[:, 1]
    return pd.Series(probabilities, index=df.index)


def assign_risk_tier(
    probability: pd.Series,
    high_threshold: float = HIGH_RISK_THRESHOLD,
    medium_threshold: float = MEDIUM_RISK_THRESHOLD,
) -> pd.Series:
    """
    Assign a High/Medium/Low risk tier based on churn probability.

    Args:
        probability: Series of churn probabilities.
        high_threshold: Minimum probability for the "High" tier.
        medium_threshold: Minimum probability for the "Medium" tier.

    Returns:
        Series of tier labels ("High", "Medium", "Low").
    """
    return pd.cut(
        probability,
        bins=[-0.01, medium_threshold, high_threshold, 1.0],
        labels=["Low", "Medium", "High"],
    )


def main() -> None:
    """Score every customer, assign risk tiers, and write the results."""
    df = load_modeling_data()
    model, scaler, feature_names, model_name = load_best_model()
    print(f"Scoring with: {model_name}")

    df["ChurnProbability"] = score_customers(df, model, scaler, feature_names)
    df["RiskTier"] = assign_risk_tier(df["ChurnProbability"])

    tier_counts = df["RiskTier"].value_counts()
    print("\nRisk tier distribution:")
    print(tier_counts)

    output_cols = [ID_COLUMN, TARGET_COLUMN, "ChurnProbability", "RiskTier"]
    scored = df[output_cols]
    SCORED_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    scored.to_csv(SCORED_OUTPUT_PATH, index=False)
    print(f"\nRisk scores written to {SCORED_OUTPUT_PATH}")

    # Sanity check: every customer has a score and tier.
    assert df["ChurnProbability"].notna().all()
    assert df["RiskTier"].notna().all()
    print(f"Confirmed: all {len(df)} customers have a risk score and tier.")


if __name__ == "__main__":
    main()
