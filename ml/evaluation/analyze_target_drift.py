
import pandas as pd
import numpy as np
from pathlib import Path

# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "ml"

DATASETS = {
    "Internal Train": DATA_DIR / "internal_train.csv",
    "Validation": DATA_DIR / "validation.csv",
    "Test": DATA_DIR / "test.csv",
}

TARGET_COLUMN = "is_late_delivery"


# ============================================================
# 2. LOAD DATASETS
# ============================================================

def load_datasets():
    datasets = {}

    for name, path in DATASETS.items():
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found: {path}")

        datasets[name] = pd.read_csv(path)

    return datasets


# ============================================================
# 3. CALCULATE TARGET DISTRIBUTION
# ============================================================

def calculate_target_distribution(datasets):
    results = []

    for name, df in datasets.items():

        if TARGET_COLUMN not in df.columns:
            raise ValueError(f"Missing target in {name}")

        target = df[TARGET_COLUMN].dropna()

        counts = target.value_counts().reindex([0, 1], fill_value=0)
        percentages = target.value_counts(normalize=True).reindex(
            [0, 1], fill_value=0
        ) * 100

        results.append({
            "dataset": name,
            "total_records": len(df),
            "on_time_count": int(counts[0]),
            "late_count": int(counts[1]),
            "on_time_rate": percentages[0],
            "late_rate": percentages[1],
        })

    return pd.DataFrame(results)


# ============================================================
# 4. COMPARE TARGET DISTRIBUTIONS
# ============================================================

def compare_target_distributions(distribution_df):
    results = []

    datasets = distribution_df.to_dict("records")

    for i in range(len(datasets)):
        for j in range(i + 1, len(datasets)):

            reference = datasets[i]
            comparison = datasets[j]

            rate_difference = (
                comparison["late_rate"] - reference["late_rate"]
            )

            results.append({
                "comparison": (
                    f'{reference["dataset"]} vs '
                    f'{comparison["dataset"]}'
                ),
                "reference_late_rate": reference["late_rate"],
                "comparison_late_rate": comparison["late_rate"],
                "late_rate_difference_pp": rate_difference,
                "absolute_difference_pp": abs(rate_difference),
            })

    return pd.DataFrame(results)


# ============================================================
# 5. MAIN
# ============================================================

if __name__ == "__main__":

    datasets = load_datasets()

    distribution_df = calculate_target_distribution(datasets)
    comparison_df = compare_target_distributions(distribution_df)

    print("\n" + "=" * 75)
    print("TARGET DISTRIBUTION ANALYSIS")
    print("=" * 75)

    print("\nTARGET DISTRIBUTION BY DATASET")

    print(
        distribution_df.to_string(
            index=False,
            formatters={
                "on_time_rate": lambda x: f"{x:.2f}%",
                "late_rate": lambda x: f"{x:.2f}%",
            }
        )
    )

    print("\nTARGET DISTRIBUTION COMPARISONS")

    print(
        comparison_df.to_string(
            index=False,
            formatters={
                "reference_late_rate": lambda x: f"{x:.2f}%",
                "comparison_late_rate": lambda x: f"{x:.2f}%",
                "late_rate_difference_pp": lambda x: f"{x:+.2f}",
                "absolute_difference_pp": lambda x: f"{x:.2f}",
            }
        )
    )

    # Save reports
    report_dir = PROJECT_ROOT / "data" / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    distribution_df.to_csv(
        report_dir / "target_distribution.csv",
        index=False
    )

    comparison_df.to_csv(
        report_dir / "target_drift_comparison.csv",
        index=False
    )

    print("\nReports saved successfully!")
    print(f"Output directory: {report_dir}")
