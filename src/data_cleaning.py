"""
data_cleaning.py

Loads the raw IBM Telco Customer Churn CSV, fixes known data quality issues,
and writes an analysis-ready dataset to data/processed/.

Business context (see FINAL_PROJECT_SPECIFICATION.md, Section 2-3):
This is the foundation step for all five business questions — every downstream
SQL query, chart, and model depends on this module producing a trustworthy
dataset.

Known issues handled here:
1. `TotalCharges` is stored as a string and is blank for customers with
   tenure == 0 (brand-new customers who have not been billed yet). These are
   coerced to numeric with blanks set to 0.0, since a customer with no tenure
   has, by definition, no accumulated charges.
2. Several service columns use "No phone service" / "No internet service" as
   a stand-in for "No" (i.e. the customer doesn't have the prerequisite
   service, so naturally doesn't have the add-on either). These are
   normalized to a plain "No" for consistent categorical analysis.
3. Duplicate customerIDs are checked for and would be dropped (keeping the
   first occurrence) if found — none exist in the current source file, but
   the check runs every time so this remains true if the source changes.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
RAW_DATA_PATH = Path("data/raw/Telco-Customer-Churn.csv")
PROCESSED_DATA_PATH = Path("data/processed/telco_cleaned.csv")

# Columns that use "No phone service" / "No internet service" as a variant
# of "No" and should be normalized for consistent categorical analysis.
SERVICE_VARIANT_COLUMNS: list[str] = [
    "MultipleLines",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]


def load_raw_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Load the raw Telco Customer Churn CSV from disk.

    Args:
        path: Path to the raw CSV file.

    Returns:
        DataFrame with the raw, unmodified data.
    """
    return pd.read_csv(path)


def fix_total_charges(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert TotalCharges from string to float.

    TotalCharges is blank for customers with tenure == 0 (new customers who
    have not yet been billed). These are set to 0.0. Any other non-numeric
    value is treated as a genuine data error and raises, rather than being
    silently dropped.

    Args:
        df: DataFrame containing a raw 'TotalCharges' string column and a
            'tenure' integer column.

    Returns:
        DataFrame with 'TotalCharges' converted to float64.
    """
    df = df.copy()
    total_charges_numeric = pd.to_numeric(
        df["TotalCharges"].astype(str).str.strip(), errors="coerce"
    )

    # Blank TotalCharges should only occur for tenure == 0 customers.
    # Confirm that assumption holds before silently filling with 0.
    blank_mask = total_charges_numeric.isna()
    unexpected = df.loc[blank_mask & (df["tenure"] != 0)]
    if len(unexpected) > 0:
        raise ValueError(
            f"Found {len(unexpected)} row(s) with unparseable TotalCharges "
            "and tenure != 0 — this violates the expected data pattern and "
            "needs manual review before proceeding."
        )

    total_charges_numeric = total_charges_numeric.fillna(0.0)
    df["TotalCharges"] = total_charges_numeric
    return df


def normalize_service_variants(
    df: pd.DataFrame, columns: list[str] = SERVICE_VARIANT_COLUMNS
) -> pd.DataFrame:
    """
    Normalize "No phone service" / "No internet service" values to "No".

    These variant labels only exist because the customer lacks the
    prerequisite service (phone or internet); for the purposes of analyzing
    whether a customer has a given add-on, they are equivalent to "No".

    Args:
        df: DataFrame containing the service columns to normalize.
        columns: List of column names to normalize.

    Returns:
        DataFrame with variant labels replaced by "No" in the given columns.
    """
    df = df.copy()
    replacements = {"No phone service": "No", "No internet service": "No"}
    for col in columns:
        df[col] = df[col].replace(replacements)
    return df


def check_duplicate_customer_ids(df: pd.DataFrame) -> pd.DataFrame:
    """
    Verify (and resolve) duplicate customerID values.

    The spec calls for verifying rather than assuming duplicates don't exist.
    If duplicates are found, the first occurrence is kept and the rest
    dropped; the count of dropped rows is printed for the reconciliation
    record required by Milestone 2's completion criteria.

    Args:
        df: DataFrame containing a 'customerID' column.

    Returns:
        DataFrame with duplicate customerIDs removed (first occurrence kept).
    """
    df = df.copy()
    n_duplicates = df["customerID"].duplicated().sum()
    if n_duplicates > 0:
        print(f"WARNING: found {n_duplicates} duplicate customerID row(s); "
              "keeping first occurrence of each.")
        df = df.drop_duplicates(subset="customerID", keep="first")
    else:
        print("No duplicate customerIDs found.")
    return df


def clean_data(raw_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Run the full cleaning pipeline end-to-end.

    Args:
        raw_path: Path to the raw CSV file.

    Returns:
        Cleaned, analysis-ready DataFrame.
    """
    raw_row_count = len(pd.read_csv(raw_path))

    df = load_raw_data(raw_path)
    df = check_duplicate_customer_ids(df)
    df = fix_total_charges(df)
    df = normalize_service_variants(df)

    dropped = raw_row_count - len(df)
    print(f"Raw rows: {raw_row_count} | Cleaned rows: {len(df)} | Dropped: {dropped}")

    return df


def main() -> None:
    """Run the cleaning pipeline and write the result to data/processed/."""
    df = clean_data()
    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DATA_PATH, index=False)
    print(f"Cleaned dataset written to {PROCESSED_DATA_PATH}")


if __name__ == "__main__":
    main()
