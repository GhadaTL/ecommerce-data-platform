
import pandas as pd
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


# 2. Load the final Train and Test datasets
train_df = pd.read_csv("data/ml/train.csv")
test_df = pd.read_csv("data/ml/test.csv")

print("Train shape:", train_df.shape)
print("Test shape:", test_df.shape)


# 3. Separate features and target
excluded_columns = [
    "order_id",
    "order_purchase_timestamp",
    TARGET_COLUMN,
]

X_train = train_df.drop(columns=excluded_columns)
y_train = train_df[TARGET_COLUMN]

X_test = test_df.drop(columns=excluded_columns)
y_test = test_df[TARGET_COLUMN]


# 4. Build the final ML pipeline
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


# 5. Define the threshold selected on Validation
FINAL_THRESHOLD = 0.65


# 6. Start the final MLflow Run
with mlflow.start_run(run_name="logistic_regression_final"):

    # Log parameters
    mlflow.log_params({
        "model_type": "LogisticRegression",
        "class_weight": "balanced",
        "max_iter": 1000,
        "random_state": 42,
        "training_dataset": "train.csv",
        "test_dataset": "test.csv",
        "final_threshold": FINAL_THRESHOLD,
    })

    # Train on the complete Train dataset
    print("\nTraining final model...")

    model.fit(X_train, y_train)

    print("Training completed!")

    # Predict probabilities on Test
    y_proba = model.predict_proba(X_test)[:, 1]

    # Predictions with default threshold 0.5
    y_pred_05 = (y_proba >= 0.5).astype(int)

    # Predictions with selected threshold 0.65
    y_pred_final = (y_proba >= FINAL_THRESHOLD).astype(int)

    # 7. Evaluate using threshold 0.5
    accuracy_05 = accuracy_score(y_test, y_pred_05)
    precision_05 = precision_score(
        y_test, y_pred_05, zero_division=0
    )
    recall_05 = recall_score(
        y_test, y_pred_05, zero_division=0
    )
    f1_05 = f1_score(y_test, y_pred_05, zero_division=0)

    # 8. Evaluate using the selected threshold 0.65
    accuracy = accuracy_score(y_test, y_pred_final)
    precision = precision_score(
        y_test, y_pred_final, zero_division=0
    )
    recall = recall_score(
        y_test, y_pred_final, zero_division=0
    )
    f1 = f1_score(y_test, y_pred_final, zero_division=0)

    roc_auc = roc_auc_score(y_test, y_proba)
    pr_auc = average_precision_score(y_test, y_proba)

    # 9. Print final results
    print("\n===== FINAL MODEL RESULTS - TEST =====")
    print("Threshold:", FINAL_THRESHOLD)

    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-score:  {f1:.4f}")
    print(f"ROC-AUC:   {roc_auc:.4f}")
    print(f"PR-AUC:    {pr_auc:.4f}")

    print("\n===== COMPARISON WITH THRESHOLD 0.5 =====")
    print(f"Accuracy:  {accuracy_05:.4f}")
    print(f"Precision: {precision_05:.4f}")
    print(f"Recall:    {recall_05:.4f}")
    print(f"F1-score:  {f1_05:.4f}")

    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred_final)

    print("\nConfusion Matrix (threshold 0.65):")
    print(cm)

    # Classification Report
    report = classification_report(
        y_test,
        y_pred_final,
        zero_division=0,
    )

    print("\nClassification Report:")
    print(report)

    # 10. Log final evaluation metrics
    mlflow.log_metrics({
        "test_accuracy": accuracy,
        "test_precision": precision,
        "test_recall": recall,
        "test_f1_score": f1,
        "test_roc_auc": roc_auc,
        "test_pr_auc": pr_auc,
        "test_accuracy_threshold_05": accuracy_05,
        "test_precision_threshold_05": precision_05,
        "test_recall_threshold_05": recall_05,
        "test_f1_threshold_05": f1_05,
    })

    # 11. Log the final trained model
    mlflow.sklearn.log_model(
        sk_model=model,
        name="logistic_regression_final_model",
        skops_trusted_types=["numpy.dtype"],
    )

print("\nFinal training and testing completed successfully!")
