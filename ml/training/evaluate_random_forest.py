
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
)
from sklearn.pipeline import Pipeline

from preprocess import build_preprocessor, TARGET_COLUMN


# 1. Load datasets
train_df = pd.read_csv("data/ml/internal_train.csv")
validation_df = pd.read_csv("data/ml/validation.csv")

# 2. Separate features and target
excluded_columns = [
    "order_id",
    "order_purchase_timestamp",
    TARGET_COLUMN,
]

X_train = train_df.drop(columns=excluded_columns)
y_train = train_df[TARGET_COLUMN]

X_validation = validation_df.drop(columns=excluded_columns)
y_validation = validation_df[TARGET_COLUMN]

# 3. Build Random Forest pipeline
model = Pipeline(
    steps=[
        ("preprocessor", build_preprocessor()),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                min_samples_split=10,
                min_samples_leaf=4,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1,
            ),
        ),
    ]
)

# 4. Train on Internal Train
print("Training Random Forest...")
model.fit(X_train, y_train)

# 5. Predict on Validation
y_pred = model.predict(X_validation)
y_proba = model.predict_proba(X_validation)[:, 1]

# 6. Evaluate at default threshold (0.5)
print("\n===== RANDOM FOREST - VALIDATION RESULTS =====")

print(f"Accuracy:  {accuracy_score(y_validation, y_pred):.4f}")
print(
    f"Precision: "
    f"{precision_score(y_validation, y_pred, zero_division=0):.4f}"
)
print(
    f"Recall:    "
    f"{recall_score(y_validation, y_pred, zero_division=0):.4f}"
)
print(
    f"F1-score:  "
    f"{f1_score(y_validation, y_pred, zero_division=0):.4f}"
)
print(f"ROC-AUC:   {roc_auc_score(y_validation, y_proba):.4f}")
print(
    f"PR-AUC:    "
    f"{average_precision_score(y_validation, y_proba):.4f}"
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_validation, y_pred))

# 7. Threshold comparison
print("\n===== THRESHOLD COMPARISON =====")

thresholds = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

for threshold in thresholds:
    y_threshold_pred = (y_proba >= threshold).astype(int)

    precision = precision_score(
        y_validation, y_threshold_pred, zero_division=0
    )
    recall = recall_score(
        y_validation, y_threshold_pred, zero_division=0
    )
    f1 = f1_score(
        y_validation, y_threshold_pred, zero_division=0
    )

    print(
        f"Threshold: {threshold:.1f} | "
        f"Precision: {precision:.4f} | "
        f"Recall: {recall:.4f} | "
        f"F1: {f1:.4f}"
    )

print("\nRandom Forest evaluation completed!")
