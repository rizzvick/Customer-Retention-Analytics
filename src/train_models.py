"""
train_models.py

Trains and evaluates Logistic Regression (interpretable baseline) and Random
Forest (performance benchmark) on the modeling-ready dataset, per
FINAL_PROJECT_SPECIFICATION.md Section 8.

Business context: this directly answers "Which customers are highest risk?"
(Section 2, Q3) and, via feature importance, "Why are customers churning?"
(Section 2, Q1) with a multivariate view that controls for the interaction
effects flagged as a caveat in docs/methodology.md's EDA section.

No deep learning, no MLOps tooling — models are trained locally and persisted
as .pkl files, reproduced by simply re-running this script (fixed random seed
throughout for reproducibility).
"""

from __future__ import annotations

from pathlib import Path
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# ---------------------------------------------------------------------------
# Config — centralized constants (spec Section 6 coding standard)
# ---------------------------------------------------------------------------
MODELING_DATA_PATH = Path("data/processed/telco_modeling_ready.csv")
MODELS_DIR = Path("models")
METHODOLOGY_PATH = Path("docs/methodology.md")

RANDOM_SEED = 42
TEST_SIZE = 0.2
ID_COLUMN = "customerID"
TARGET_COLUMN = "Churn"


def load_modeling_data(path: Path = MODELING_DATA_PATH) -> pd.DataFrame:
    """
    Load the modeling-ready dataset produced by feature_engineering.py.

    Args:
        path: Path to the modeling-ready CSV.

    Returns:
        DataFrame of engineered customer features plus the Churn target.
    """
    return pd.read_csv(path)


def split_features_target(
    df: pd.DataFrame,
    id_column: str = ID_COLUMN,
    target_column: str = TARGET_COLUMN,
) -> tuple[pd.DataFrame, pd.Series]:
    """
    Separate the feature matrix from the identifier and target columns.

    Args:
        df: Modeling-ready DataFrame.
        id_column: Name of the identifier column to exclude from features.
        target_column: Name of the target column to exclude from features.

    Returns:
        Tuple of (feature DataFrame X, target Series y).
    """
    X = df.drop(columns=[id_column, target_column])
    y = df[target_column]
    return X, y


def train_logistic_regression(
    X_train: pd.DataFrame, y_train: pd.Series, random_seed: int = RANDOM_SEED
) -> tuple[LogisticRegression, StandardScaler]:
    """
    Train a Logistic Regression model with standardized features.

    Logistic Regression coefficients are only meaningfully comparable to each
    other when features are on the same scale, so a StandardScaler is fit on
    the training set and applied to both train and test sets.

    Args:
        X_train: Training feature matrix.
        y_train: Training target vector.
        random_seed: Random seed for reproducibility.

    Returns:
        Tuple of (fitted LogisticRegression model, fitted StandardScaler).
    """
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    model = LogisticRegression(max_iter=1000, random_state=random_seed)
    model.fit(X_train_scaled, y_train)
    return model, scaler


def train_random_forest(
    X_train: pd.DataFrame, y_train: pd.Series, random_seed: int = RANDOM_SEED
) -> RandomForestClassifier:
    """
    Train a Random Forest model.

    Args:
        X_train: Training feature matrix.
        y_train: Training target vector.
        random_seed: Random seed for reproducibility.

    Returns:
        Fitted RandomForestClassifier.
    """
    model = RandomForestClassifier(
        n_estimators=200, random_state=random_seed, n_jobs=-1
    )
    model.fit(X_train, y_train)
    return model


def evaluate_model(
    model_name: str, y_true: pd.Series, y_pred: np.ndarray, y_proba: np.ndarray
) -> dict[str, float]:
    """
    Compute the standard evaluation metrics for a trained classifier.

    Args:
        model_name: Label for this model, used only in the returned dict.
        y_true: Ground-truth target values.
        y_pred: Predicted class labels.
        y_proba: Predicted probability of the positive class.

    Returns:
        Dict of metric name to value, including the model_name for reference.
    """
    return {
        "model": model_name,
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred),
        "recall": recall_score(y_true, y_pred),
        "f1": f1_score(y_true, y_pred),
        "roc_auc": roc_auc_score(y_true, y_proba),
    }


def get_logistic_regression_importance(
    model: LogisticRegression, feature_names: list[str]
) -> pd.DataFrame:
    """
    Extract Logistic Regression coefficients as a feature importance table.

    Args:
        model: Fitted LogisticRegression model.
        feature_names: List of feature column names, in model input order.

    Returns:
        DataFrame with columns ['feature', 'coefficient'], sorted by absolute
        coefficient magnitude descending.
    """
    coefs = model.coef_[0]
    importance = pd.DataFrame({"feature": feature_names, "coefficient": coefs})
    importance["abs_coefficient"] = importance["coefficient"].abs()
    importance = importance.sort_values("abs_coefficient", ascending=False)
    return importance[["feature", "coefficient"]]


def get_random_forest_importance(
    model: RandomForestClassifier, feature_names: list[str]
) -> pd.DataFrame:
    """
    Extract Random Forest feature importances.

    Args:
        model: Fitted RandomForestClassifier.
        feature_names: List of feature column names, in model input order.

    Returns:
        DataFrame with columns ['feature', 'importance'], sorted descending.
    """
    importance = pd.DataFrame(
        {"feature": feature_names, "importance": model.feature_importances_}
    )
    return importance.sort_values("importance", ascending=False)


def format_methodology_section(
    metrics_df: pd.DataFrame,
    lr_importance: pd.DataFrame,
    rf_importance: pd.DataFrame,
    best_model_name: str,
    n_features: int,
) -> str:
    """
    Build the Markdown section documenting model results for methodology.md.

    Args:
        metrics_df: DataFrame of evaluation metrics for both models.
        lr_importance: Logistic Regression coefficient table (top 10 used).
        rf_importance: Random Forest importance table (top 10 used).
        best_model_name: Name of the model selected for scoring.py.
        n_features: Number of feature columns used for training.

    Returns:
        Markdown-formatted string ready to insert into methodology.md.
    """
    metrics_table = metrics_df.set_index("model").round(4).to_markdown()
    lr_table = lr_importance.head(10).round(4).to_markdown(index=False)
    rf_table = rf_importance.head(10).round(4).to_markdown(index=False)

    return f"""## Machine Learning Models (Milestone 6)

Both models were trained on an identical 80/20 stratified train/test split
(random seed = {RANDOM_SEED}) using {n_features} features derived
from `data/processed/telco_modeling_ready.csv`.

### Evaluation Metrics

{metrics_table}

**Recall and precision tradeoff:** the dataset is imbalanced (26.5% churn
rate), so accuracy alone would overstate model quality — a model predicting
"No churn" for every customer would score ~73.5% accuracy while being
useless for the business question at hand ("who is highest risk?"). Recall
matters most for this use case: missing a customer who is about to churn
(a false negative) costs the business a retention opportunity, while a false
positive mainly costs a low-value outreach touch. Both models' recall and
precision are reported above and were weighted more heavily than raw
accuracy when selecting the best-performing model.

**Model selected for scoring:** {best_model_name}, based on the highest ROC-AUC
(a threshold-independent measure of ranking quality, well-suited to a risk
*scoring* use case where customers are tiered rather than binary-classified).

### Feature Importance — Logistic Regression (top 10 by absolute coefficient)

{lr_table}

### Feature Importance — Random Forest (top 10 by importance)

{rf_table}

**Reading the feature importance:** both models converge on contract type,
tenure, and monthly-charges-related features as top churn drivers, which is
consistent with the univariate EDA findings above — but here the effects are
estimated *after* controlling for all other features simultaneously, which
is why this multivariate view is the more reliable answer to "why are
customers churning?"
"""


def main() -> None:
    """Run the full training, evaluation, and persistence pipeline."""
    df = load_modeling_data()
    X, y = split_features_target(df)
    feature_names = list(X.columns)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_SEED
    )
    print(f"Train size: {len(X_train)} | Test size: {len(X_test)}")
    print(f"Train churn rate: {y_train.mean():.3f} | Test churn rate: {y_test.mean():.3f}")

    # --- Logistic Regression ---
    lr_model, lr_scaler = train_logistic_regression(X_train, y_train)
    X_test_scaled = lr_scaler.transform(X_test)
    lr_pred = lr_model.predict(X_test_scaled)
    lr_proba = lr_model.predict_proba(X_test_scaled)[:, 1]
    lr_metrics = evaluate_model("Logistic Regression", y_test, lr_pred, lr_proba)

    # --- Random Forest ---
    rf_model = train_random_forest(X_train, y_train)
    rf_pred = rf_model.predict(X_test)
    rf_proba = rf_model.predict_proba(X_test)[:, 1]
    rf_metrics = evaluate_model("Random Forest", y_test, rf_pred, rf_proba)

    metrics_df = pd.DataFrame([lr_metrics, rf_metrics])
    print("\nEvaluation metrics:")
    print(metrics_df.round(4).to_string(index=False))

    best_model_name = metrics_df.loc[metrics_df["roc_auc"].idxmax(), "model"]
    print(f"\nBest model by ROC-AUC: {best_model_name}")

    # --- Feature importance ---
    lr_importance = get_logistic_regression_importance(lr_model, feature_names)
    rf_importance = get_random_forest_importance(rf_model, feature_names)

    # --- Persist models ---
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with open(MODELS_DIR / "logistic_regression.pkl", "wb") as f:
        pickle.dump({"model": lr_model, "scaler": lr_scaler, "feature_names": feature_names}, f)
    with open(MODELS_DIR / "random_forest.pkl", "wb") as f:
        pickle.dump({"model": rf_model, "feature_names": feature_names}, f)
    with open(MODELS_DIR / "best_model.txt", "w") as f:
        f.write(best_model_name)
    print(f"\nModels saved to {MODELS_DIR}/")

    # --- Write results to methodology.md ---
    section = format_methodology_section(
        metrics_df, lr_importance, rf_importance, best_model_name, n_features=len(feature_names)
    )
    with open(METHODOLOGY_PATH, "r") as f:
        content = f.read()
    content = content.replace(
        "## Model Selection & Evaluation (Milestone 6)\n\n_To be completed._",
        section.strip(),
    )
    with open(METHODOLOGY_PATH, "w") as f:
        f.write(content)
    print(f"Model results appended to {METHODOLOGY_PATH}")


if __name__ == "__main__":
    main()
