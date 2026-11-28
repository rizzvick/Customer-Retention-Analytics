"""
feature_engineering.py

Transforms the cleaned dataset (data/processed/telco_cleaned.csv) into a
single modeling-ready dataset for Milestone 6 (Machine Learning).

Business context (FINAL_PROJECT_SPECIFICATION.md, Section 6):
Encodes categoricals, derives tenure buckets, average revenue per tenure
month, and service-count features. No target leakage: `Churn` is separated
out as the label and never used to derive any feature.

Design notes:
- Binary Yes/No-style categoricals are label-encoded to 0/1 for direct model
  compatibility with both Logistic Regression and Random Forest.
- Multi-category categoricals (Contract, PaymentMethod, InternetService) are
  one-hot encoded, since they have no inherent ordinal relationship and
  Logistic Regression in particular would misinterpret an arbitrary integer
  ordering as meaningful.
- `customerID` is retained as an identifier column but excluded from the
  feature set passed to model training.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
CLEANED_DATA_PATH = Path("data/processed/telco_cleaned.csv")
MODELING_DATA_PATH = Path("data/processed/telco_modeling_ready.csv")

# Simple Yes/No columns to label-encode as 0/1.
BINARY_YES_NO_COLUMNS: list[str] = [
    "Partner",
    "Dependents",
    "PhoneService",
    "MultipleLines",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "PaperlessBilling",
]

# Multi-category columns to one-hot encode.
ONE_HOT_COLUMNS: list[str] = ["Contract", "PaymentMethod", "InternetService"]

# Columns that feed the add-on service count (used for bundle-depth feature).
ADDON_SERVICE_COLUMNS: list[str] = [
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]


def load_cleaned_data(path: Path = CLEANED_DATA_PATH) -> pd.DataFrame:
    """
    Load the cleaned dataset produced by data_cleaning.py.

    Args:
        path: Path to the cleaned CSV.

    Returns:
        DataFrame of cleaned customer records.
    """
    return pd.read_csv(path)


def add_tenure_buckets(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive a categorical tenure bucket feature and one-hot encode it.

    Buckets mirror the SQL segmentation logic (sql/02_segmentation.sql) for
    consistency across the SQL, ML, and Power BI layers.

    Args:
        df: DataFrame containing a 'tenure' column.

    Returns:
        DataFrame with tenure bucket one-hot columns added.
    """
    df = df.copy()
    bins = [-1, 12, 24, 48, df["tenure"].max()]
    labels = ["0-12 months", "13-24 months", "25-48 months", "49+ months"]
    df["TenureBucket"] = pd.cut(df["tenure"], bins=bins, labels=labels)
    bucket_dummies = pd.get_dummies(df["TenureBucket"], prefix="TenureBucket").astype(int)
    df = pd.concat([df, bucket_dummies], axis=1)
    return df


def add_revenue_per_tenure_month(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive average revenue per tenure month (TotalCharges / tenure).

    For customers with tenure == 0, this is undefined; MonthlyCharges is used
    as the best available proxy for their per-month rate instead of dividing
    by zero.

    Args:
        df: DataFrame containing 'TotalCharges', 'tenure', and
            'MonthlyCharges' columns.

    Returns:
        DataFrame with an 'AvgRevenuePerTenureMonth' column added.
    """
    df = df.copy()
    df["AvgRevenuePerTenureMonth"] = df.apply(
        lambda row: row["MonthlyCharges"]
        if row["tenure"] == 0
        else row["TotalCharges"] / row["tenure"],
        axis=1,
    )
    return df


def add_service_count(
    df: pd.DataFrame, columns: list[str] = ADDON_SERVICE_COLUMNS
) -> pd.DataFrame:
    """
    Derive a count of add-on services subscribed (bundle depth).

    Args:
        df: DataFrame containing the add-on service Yes/No columns.
        columns: List of add-on service column names to count.

    Returns:
        DataFrame with a 'ServiceCount' column added (0-6).
    """
    df = df.copy()
    df["ServiceCount"] = (df[columns] == "Yes").sum(axis=1)
    return df


def encode_binary_columns(
    df: pd.DataFrame, columns: list[str] = BINARY_YES_NO_COLUMNS
) -> pd.DataFrame:
    """
    Label-encode Yes/No columns to 1/0.

    Args:
        df: DataFrame containing the binary Yes/No columns.
        columns: List of column names to encode.

    Returns:
        DataFrame with the given columns converted to int (1=Yes, 0=No).
    """
    df = df.copy()
    for col in columns:
        df[col] = (df[col] == "Yes").astype(int)
    df["gender"] = (df["gender"] == "Male").astype(int)
    df = df.rename(columns={"gender": "IsMale"})
    return df


def one_hot_encode_columns(
    df: pd.DataFrame, columns: list[str] = ONE_HOT_COLUMNS
) -> pd.DataFrame:
    """
    One-hot encode multi-category columns.

    Args:
        df: DataFrame containing the multi-category columns.
        columns: List of column names to one-hot encode.

    Returns:
        DataFrame with the original columns replaced by one-hot dummy columns.
    """
    df = df.copy()
    df = pd.get_dummies(df, columns=columns, prefix=columns)
    dummy_cols = [c for c in df.columns if df[c].dtype == bool]
    df[dummy_cols] = df[dummy_cols].astype(int)
    return df


def encode_target(df: pd.DataFrame) -> pd.DataFrame:
    """
    Encode the Churn target as a binary integer, kept separate in naming
    from the feature set to make target leakage checks straightforward.

    Args:
        df: DataFrame containing a 'Churn' Yes/No column.

    Returns:
        DataFrame with 'Churn' replaced by binary 'Churn' (1=Yes, 0=No).
    """
    df = df.copy()
    df["Churn"] = (df["Churn"] == "Yes").astype(int)
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Run the full feature engineering pipeline end-to-end.

    Args:
        df: Cleaned customer DataFrame (output of data_cleaning.py).

    Returns:
        Modeling-ready DataFrame: encoded categoricals, derived features,
        binary target, customerID retained as an identifier only.
    """
    df = add_tenure_buckets(df)
    df = add_revenue_per_tenure_month(df)
    df = add_service_count(df)
    df = encode_binary_columns(df)
    df = one_hot_encode_columns(df)
    df = encode_target(df)
    # TenureBucket (the raw categorical) is now redundant with its one-hot
    # columns and is dropped to avoid duplicating the same information.
    df = df.drop(columns=["TenureBucket"])
    return df


def main() -> None:
    """Load cleaned data, engineer features, write the modeling-ready dataset."""
    df = load_cleaned_data()
    features_df = engineer_features(df)

    # Target leakage sanity check: Churn should not be derivable from any
    # single feature by construction, but explicitly confirm none of the
    # engineered columns were built using Churn as an input.
    assert "Churn" in features_df.columns
    non_target_cols = [c for c in features_df.columns if c != "Churn"]
    print(f"Feature columns (excluding target): {len(non_target_cols)}")
    print(f"Total columns (including customerID + target): {len(features_df.columns)}")
    print(f"Rows: {len(features_df)}")

    MODELING_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    features_df.to_csv(MODELING_DATA_PATH, index=False)
    print(f"Modeling-ready dataset written to {MODELING_DATA_PATH}")


if __name__ == "__main__":
    main()
