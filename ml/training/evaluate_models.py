
import pandas as pd
import numpy as np
import mlflow

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
)
from sklearn.pipeline import Pipeline

from preprocess import build_preprocessor, TARGET_COLUMN


# 1. Configure MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("late_delivery_prediction")


# 2. Load Internal Train and Validation datasets
train_df = pd.read_csv("data/ml/internal_train.csv")
validation_df = pd.read_csv("data/ml/validation.csv")


# 3. Exclude metadata and target from features
excluded_columns = [
    "order_id",
    "order_purchase_timestamp",
    TARGET_COLUMN,
]

X_train = train_df.drop(columns=excluded_columns)
y_train = train_df[TARGET_COLUMN]

X_validation = validation_df.drop(columns=excluded_columns)
y_validation = validation_df[TARGET_COLUMN]


# 4. Build the complete ML pipeline
model = Pipeline(
    steps=[
        ("preprocessor", build_preprocessor()),
        (
            "classifier",
            LogisticRegression(
                class_weight="balanced",
                max_iter=1000,
                random_state=42,
            ),
        ),
    ]
)


# 5. Start MLflow Run
with mlflow.start_run(run_name="logistic_regression_balanced"):
        # Log model parameters
    mlflow.log_params({
        "model_type": "LogisticRegression",
        "class_weight": "balanced",
        "max_iter": 1000,
        "random_state": 42,
    })
    # Train ONLY on Internal Train
    model.fit(X_train, y_train)

    # Predict on Validation
    y_pred = model.predict(X_validation)
    y_proba = model.predict_proba(X_validation)[:, 1]

    # 6. Evaluate
    accuracy = accuracy_score(y_validation, y_pred)
    precision = precision_score(
        y_validation, y_pred, zero_division=0
    )
    recall = recall_score(
        y_validation, y_pred, zero_division=0
    )
    f1 = f1_score(y_validation, y_pred, zero_division=0)
    roc_auc = roc_auc_score(y_validation, y_proba)
    pr_auc = average_precision_score(y_validation, y_proba)

        # Log standard evaluation metrics (threshold = 0.5)
    mlflow.log_metrics({
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
    })

    print("\n===== LOGISTIC REGRESSION - VALIDATION RESULTS =====")
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-score:  {f1:.4f}")
    print(f"ROC-AUC:   {roc_auc:.4f}")
    print(f"PR-AUC:    {pr_auc:.4f}")

    cm = confusion_matrix(y_validation, y_pred)
    print("\nConfusion Matrix:")
    print(cm)

    report = classification_report(y_validation, y_pred)
    print("\nClassification Report:")
    print(report)

    # 7. Threshold analysis on Validation
    results = []

    for threshold in np.arange(0.10, 0.81, 0.01):
        y_pred_threshold = (y_proba >= threshold).astype(int)

        threshold_precision = precision_score(
            y_validation, y_pred_threshold, zero_division=0
        )
        threshold_recall = recall_score(
            y_validation, y_pred_threshold, zero_division=0
        )
        threshold_f1 = f1_score(
            y_validation, y_pred_threshold, zero_division=0
        )

        results.append({
            "threshold": threshold,
            "precision": threshold_precision,
            "recall": threshold_recall,
            "f1": threshold_f1,
        })

    results_df = pd.DataFrame(results)

    print("\n===== BEST VALIDATION THRESHOLDS =====")
    print(
        results_df.sort_values("f1", ascending=False).head(10)
    )

        # Get the threshold with the highest validation F1-score
    best_row = results_df.loc[results_df["f1"].idxmax()]

    best_threshold = float(best_row["threshold"])
    best_precision = float(best_row["precision"])
    best_recall = float(best_row["recall"])
    best_f1 = float(best_row["f1"])

    # Log best threshold results
    mlflow.log_metrics({
        "best_threshold": best_threshold,
        "best_threshold_precision": best_precision,
        "best_threshold_recall": best_recall,
        "best_threshold_f1": best_f1,
    })
        # Log the trained model
    mlflow.sklearn.log_model(
    sk_model=model,
    name="logistic_regression_model",
    skops_trusted_types=["numpy.dtype"]
)

print("\nTraining and validation completed successfully!")
