
from pathlib import Path

import joblib
import pandas as pd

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

from preprocess import (
    build_preprocessor,
    TARGET_COLUMN,
)


# 1. Load datasets
train_df = pd.read_csv("data/ml/train.csv")
test_df = pd.read_csv("data/ml/test.csv")


# 2. Separate features and target
excluded_columns = [
    "order_id",
    "order_purchase_timestamp",
    TARGET_COLUMN,
]

X_train = train_df.drop(columns=excluded_columns)
y_train = train_df[TARGET_COLUMN]

X_test = test_df.drop(columns=excluded_columns)
y_test = test_df[TARGET_COLUMN]


# 3. Build the complete ML pipeline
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


# 4. Train only on the training dataset
model.fit(X_train, y_train)


# 5. Predict on the test dataset
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]


# 6. Evaluate the model
print("\n===== LOGISTIC REGRESSION RESULTS =====")

print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision: {precision_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y_test, y_pred, zero_division=0):.4f}")
print(f"F1-score:  {f1_score(y_test, y_pred, zero_division=0):.4f}")
print(f"ROC-AUC:   {roc_auc_score(y_test, y_proba):.4f}")
print(f"PR-AUC:    {average_precision_score(y_test, y_proba):.4f}")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))


# 7. Save the trained pipeline
output_dir = Path("ml/models")
output_dir.mkdir(parents=True, exist_ok=True)

model_path = output_dir / "logistic_regression.joblib"
joblib.dump(model, model_path)

print(f"\nModel saved to: {model_path}")
