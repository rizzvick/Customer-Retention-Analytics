"""
eda.py

Univariate/bivariate exploratory analysis of churn drivers, tied directly to
the business questions in FINAL_PROJECT_SPECIFICATION.md, Section 2:

  1. Why are customers churning?          -> contract, payment method, internet
                                              service, tenure charts
  2. Which customers are highest value?    -> tenure/monthly-charges distribution
  3. Which customers are highest risk?     -> (feeds Milestone 6 modeling)
  4. What revenue is at risk?              -> monthly charges by churn status

Every chart below is captioned with the business question it answers and
saved to outputs/figures/. This module does not modify data/processed/ — it
only reads the cleaned dataset and produces charts plus a printed summary.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
PROCESSED_DATA_PATH = Path("data/processed/telco_cleaned.csv")
FIGURES_DIR = Path("outputs/figures")

plt.rcParams["figure.dpi"] = 110
CHURN_COLORS = {"Yes": "#d9534f", "No": "#4a7fb5"}


def load_cleaned_data(path: Path = PROCESSED_DATA_PATH) -> pd.DataFrame:
    """
    Load the cleaned dataset produced by data_cleaning.py.

    Args:
        path: Path to the cleaned CSV.

    Returns:
        DataFrame of cleaned customer records.
    """
    return pd.read_csv(path)


def plot_churn_rate_by_contract(df: pd.DataFrame, out_dir: Path = FIGURES_DIR) -> Path:
    """
    Chart churn rate by contract type.

    Business question: Why are customers churning? (Section 2, Q1)
    Contract length is expected to be one of the strongest churn predictors.

    Args:
        df: Cleaned customer DataFrame.
        out_dir: Directory to save the figure to.

    Returns:
        Path to the saved figure.
    """
    rate = (
        df.groupby("Contract")["Churn"]
        .apply(lambda s: s.eq("Yes").mean() * 100)
        .reindex(["Month-to-month", "One year", "Two year"])
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(rate.index, rate.values, color="#4a7fb5")
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_title("Why customers churn: churn rate falls sharply with contract length")
    fig.tight_layout()

    out_path = out_dir / "churn_rate_by_contract.png"
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_churn_rate_by_payment_method(df: pd.DataFrame, out_dir: Path = FIGURES_DIR) -> Path:
    """
    Chart churn rate by payment method.

    Business question: Why are customers churning? (Section 2, Q1)

    Args:
        df: Cleaned customer DataFrame.
        out_dir: Directory to save the figure to.

    Returns:
        Path to the saved figure.
    """
    rate = (
        df.groupby("PaymentMethod")["Churn"]
        .apply(lambda s: s.eq("Yes").mean() * 100)
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.barh(rate.index, rate.values, color="#4a7fb5")
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set_xlabel("Churn Rate (%)")
    ax.set_title("Why customers churn: electronic check payers churn nearly 3x more")
    fig.tight_layout()

    out_path = out_dir / "churn_rate_by_payment_method.png"
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_churn_rate_by_internet_service(df: pd.DataFrame, out_dir: Path = FIGURES_DIR) -> Path:
    """
    Chart churn rate by internet service type.

    Business question: Why are customers churning? (Section 2, Q1)

    Args:
        df: Cleaned customer DataFrame.
        out_dir: Directory to save the figure to.

    Returns:
        Path to the saved figure.
    """
    rate = (
        df.groupby("InternetService")["Churn"]
        .apply(lambda s: s.eq("Yes").mean() * 100)
        .reindex(["DSL", "Fiber optic", "No"])
    )

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(rate.index, rate.values, color="#4a7fb5")
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_title("Why customers churn: fiber optic customers churn most")
    fig.tight_layout()

    out_path = out_dir / "churn_rate_by_internet_service.png"
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_tenure_distribution_by_churn(df: pd.DataFrame, out_dir: Path = FIGURES_DIR) -> Path:
    """
    Chart tenure distribution split by churn status.

    Business question: Why are customers churning? / Who is highest value?
    (Section 2, Q1 and Q2) — churned customers skew heavily toward low tenure,
    which also means they represent less lifetime value already captured.

    Args:
        df: Cleaned customer DataFrame.
        out_dir: Directory to save the figure to.

    Returns:
        Path to the saved figure.
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    for status, color in CHURN_COLORS.items():
        subset = df.loc[df["Churn"] == status, "tenure"]
        ax.hist(subset, bins=30, alpha=0.6, label=f"Churn = {status}", color=color)
    ax.set_xlabel("Tenure (months)")
    ax.set_ylabel("Customer Count")
    ax.set_title("Churned customers are heavily concentrated in early tenure")
    ax.legend()
    fig.tight_layout()

    out_path = out_dir / "tenure_distribution_by_churn.png"
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def plot_monthly_charges_by_churn(df: pd.DataFrame, out_dir: Path = FIGURES_DIR) -> Path:
    """
    Chart monthly charges distribution split by churn status.

    Business question: What revenue is at risk? (Section 2, Q4) — churned
    customers pay meaningfully more per month on average, meaning churn is
    disproportionately costly in revenue terms, not just headcount terms.

    Args:
        df: Cleaned customer DataFrame.
        out_dir: Directory to save the figure to.

    Returns:
        Path to the saved figure.
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    data = [df.loc[df["Churn"] == s, "MonthlyCharges"] for s in ["No", "Yes"]]
    box = ax.boxplot(data, tick_labels=["Retained", "Churned"], patch_artist=True)
    for patch, color in zip(box["boxes"], [CHURN_COLORS["No"], CHURN_COLORS["Yes"]]):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_ylabel("Monthly Charges ($)")
    ax.set_title("Revenue at risk: churned customers pay more per month on average")
    fig.tight_layout()

    out_path = out_dir / "monthly_charges_by_churn.png"
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def run_eda(df: pd.DataFrame, out_dir: Path = FIGURES_DIR) -> list[Path]:
    """
    Generate all EDA charts and return their paths.

    Args:
        df: Cleaned customer DataFrame.
        out_dir: Directory to save figures to.

    Returns:
        List of paths to the saved figures.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    return [
        plot_churn_rate_by_contract(df, out_dir),
        plot_churn_rate_by_payment_method(df, out_dir),
        plot_churn_rate_by_internet_service(df, out_dir),
        plot_tenure_distribution_by_churn(df, out_dir),
        plot_monthly_charges_by_churn(df, out_dir),
    ]


def main() -> None:
    """Load the cleaned dataset, generate all EDA charts, and print a summary."""
    df = load_cleaned_data()
    paths = run_eda(df)
    print(f"Overall churn rate: {df['Churn'].eq('Yes').mean() * 100:.1f}%")
    print(f"Saved {len(paths)} figures to {FIGURES_DIR}/")
    for p in paths:
        print(f"  - {p}")


if __name__ == "__main__":
    main()
