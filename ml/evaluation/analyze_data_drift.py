
import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "ml"

INTERNAL_TRAIN_PATH = DATA_DIR / "internal_train.csv"
VALIDATION_PATH = DATA_DIR / "validation.csv"
TEST_PATH = DATA_DIR / "test.csv"

# Continuous numerical features
NUMERIC_FEATURES = [
    "purchase_to_approval_hours",
    "estimated_delivery_days",
    "num_items",
    "num_sellers",
    "num_categories",
    "total_price",
    "total_freight",
    "avg_product_weight",
]

# Discrete and categorical features
CATEGORICAL_FEATURES = [
    "purchase_hour",
    "purchase_day_of_week",
    "purchase_month",
    "customer_state",
]

TARGET_COLUMN = "is_late_delivery"

METADATA_COLUMNS = [
    "order_id",
    "order_purchase_timestamp",
]

# PSI configuration
PSI_ALPHA = 0.5
PSI_BINS = 10


# ============================================================
# 2. LOAD DATASETS
# ============================================================

def load_datasets():
    """Load the three mutually exclusive chronological datasets."""

    internal_train_df = pd.read_csv(INTERNAL_TRAIN_PATH)
    validation_df = pd.read_csv(VALIDATION_PATH)
    test_df = pd.read_csv(TEST_PATH)

    print("Datasets loaded successfully!")
    print(f"Internal Train shape: {internal_train_df.shape}")
    print(f"Validation shape:     {validation_df.shape}")
    print(f"Test shape:           {test_df.shape}")

    return internal_train_df, validation_df, test_df


# ============================================================
# 3. VALIDATE FEATURES
# ============================================================

def validate_features(internal_train_df, validation_df, test_df):
    """Check that all expected columns exist in each dataset."""

    expected_columns = (
        NUMERIC_FEATURES
        + CATEGORICAL_FEATURES
        + [TARGET_COLUMN]
        + METADATA_COLUMNS
    )

    datasets = [
        ("Internal Train", internal_train_df),
        ("Validation", validation_df),
        ("Test", test_df),
    ]

    for name, df in datasets:
        missing = set(expected_columns) - set(df.columns)

        if missing:
            raise ValueError(
                f"{name} is missing columns: {sorted(missing)}"
            )

    print("\nFeature validation successful!")
    print(f"Numeric features: {len(NUMERIC_FEATURES)}")
    print(f"Categorical features: {len(CATEGORICAL_FEATURES)}")


# ============================================================
# 4. CALCULATE NUMERICAL PSI
# ============================================================

def calculate_psi(reference, comparison, bins=PSI_BINS, alpha=PSI_ALPHA):
    """
    Calculate PSI between two numerical distributions.

    Bin boundaries are defined using reference quantiles.
    Additive smoothing avoids zero proportions.
    """

    reference = pd.to_numeric(
        pd.Series(reference), errors="coerce"
    ).dropna()

    comparison = pd.to_numeric(
        pd.Series(comparison), errors="coerce"
    ).dropna()

    if reference.empty or comparison.empty:
        return np.nan

    # Define bins using reference quantiles
    quantiles = np.linspace(0, 1, bins + 1)

    bin_edges = np.unique(
        reference.quantile(quantiles).to_numpy()
    )

    if len(bin_edges) < 2:
        return np.nan

    # Extend boundaries to include all values
    bin_edges[0] = -np.inf
    bin_edges[-1] = np.inf

    reference_bins = pd.cut(
        reference,
        bins=bin_edges,
        include_lowest=True
    )

    comparison_bins = pd.cut(
        comparison,
        bins=bin_edges,
        include_lowest=True
    )

    reference_counts = reference_bins.value_counts(sort=False)
    comparison_counts = comparison_bins.value_counts(sort=False)

    # Apply additive smoothing
    n_bins = len(reference_counts)

    reference_pct = (
        reference_counts.to_numpy() + alpha
    ) / (
        len(reference) + alpha * n_bins
    )

    comparison_pct = (
        comparison_counts.to_numpy() + alpha
    ) / (
        len(comparison) + alpha * n_bins
    )

    psi = np.sum(
        (comparison_pct - reference_pct)
        * np.log(comparison_pct / reference_pct)
    )

    return float(psi)


# ============================================================
# 5. CALCULATE CATEGORICAL PSI
# ============================================================

def calculate_categorical_psi(reference, comparison, alpha=PSI_ALPHA):
    """
    Calculate smoothed PSI between categorical distributions.

    Additive smoothing handles categories absent from one dataset.
    """

    reference = (
        pd.Series(reference)
        .fillna("__MISSING__")
        .astype(str)
    )

    comparison = (
        pd.Series(comparison)
        .fillna("__MISSING__")
        .astype(str)
    )

    categories = sorted(
        set(reference.unique()) | set(comparison.unique())
    )

    if not categories:
        return np.nan

    reference_counts = (
        reference.value_counts()
        .reindex(categories, fill_value=0)
        .to_numpy()
    )

    comparison_counts = (
        comparison.value_counts()
        .reindex(categories, fill_value=0)
        .to_numpy()
    )

    n_categories = len(categories)

    reference_pct = (
        reference_counts + alpha
    ) / (
        len(reference) + alpha * n_categories
    )

    comparison_pct = (
        comparison_counts + alpha
    ) / (
        len(comparison) + alpha * n_categories
    )

    psi = np.sum(
        (comparison_pct - reference_pct)
        * np.log(comparison_pct / reference_pct)
    )

    return float(psi)


# ============================================================
# 6. INTERPRET PSI
# ============================================================

def interpret_psi(psi):
    """Interpret PSI using common practical thresholds."""

    if pd.isna(psi):
        return "Not applicable"

    elif psi < 0.10:
        return "Low drift"

    elif psi < 0.25:
        return "Moderate drift"

    else:
        return "High drift"


# ============================================================
# 7. ANALYZE ALL FEATURES
# ============================================================

def analyze_psi(reference_df, comparison_df, comparison_name):
    """Calculate PSI for all numerical and categorical features."""

    results = []

    # Numerical features
    for feature in NUMERIC_FEATURES:
        psi = calculate_psi(
            reference_df[feature],
            comparison_df[feature]
        )

        results.append({
            "feature": feature,
            "psi": psi,
            "drift_level": interpret_psi(psi),
            "comparison": comparison_name,
        })

    # Categorical features
    for feature in CATEGORICAL_FEATURES:
        psi = calculate_categorical_psi(
            reference_df[feature],
            comparison_df[feature]
        )

        results.append({
            "feature": feature,
            "psi": psi,
            "drift_level": interpret_psi(psi),
            "comparison": comparison_name,
        })

    return pd.DataFrame(results)


# ============================================================
# 8. MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    # Load datasets
    internal_train_df, validation_df, test_df = load_datasets()

    # Validate expected columns
    validate_features(
        internal_train_df,
        validation_df,
        test_df
    )

    # Internal Train vs Validation
    internal_train_vs_validation = analyze_psi(
        internal_train_df,
        validation_df,
        "Internal Train vs Validation"
    )

    # Internal Train vs Test
    internal_train_vs_test = analyze_psi(
        internal_train_df,
        test_df,
        "Internal Train vs Test"
    )

    # Validation vs Test
    validation_vs_test = analyze_psi(
        validation_df,
        test_df,
        "Validation vs Test"
    )

    # Combine results
    psi_results = pd.concat(
        [
            internal_train_vs_validation,
            internal_train_vs_test,
            validation_vs_test,
        ],
        ignore_index=True
    )

    # Display results
    print("\n" + "=" * 75)
    print("DATA DRIFT ANALYSIS - POPULATION STABILITY INDEX")
    print("=" * 75)

    print(
        psi_results.sort_values(
            ["comparison", "psi"],
            ascending=[True, False]
        ).to_string(
            index=False,
            formatters={
                "psi": lambda x: f"{x:.4f}"
                if pd.notna(x) else "N/A"
            }
        )
    )

    # Summary by drift level
    print("\n===== DRIFT SUMMARY =====")

    summary = (
        psi_results.groupby(
            ["comparison", "drift_level"]
        )
        .size()
        .unstack(fill_value=0)
    )

    print(summary)

    print("\nTotal PSI comparisons:", len(psi_results))
