
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# Target column
TARGET_COLUMN = "is_late_delivery"


# Numerical features
NUMERIC_FEATURES = [
    "purchase_hour",
    "purchase_day_of_week",
    "purchase_month",
    "purchase_to_approval_hours",
    "estimated_delivery_days",
    "num_items",
    "num_sellers",
    "num_categories",
    "total_price",
    "total_freight",
    "avg_product_weight",
]


# Categorical features
CATEGORICAL_FEATURES = [
    "customer_state"
]


def build_preprocessor():

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, NUMERIC_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )

    return preprocessor


if __name__ == "__main__":

    import pandas as pd
    import numpy as np
    from scipy.sparse import issparse

    # 1. Load datasets
    train_df = pd.read_csv("data/ml/train.csv")
    test_df = pd.read_csv("data/ml/test.csv")

    # 2. Separate features (X) and target (y)
    X_train = train_df.drop(
        columns=["order_id", "order_purchase_timestamp", TARGET_COLUMN]
    )
    y_train = train_df[TARGET_COLUMN]

    X_test = test_df.drop(
        columns=["order_id", "order_purchase_timestamp", TARGET_COLUMN]
    )
    y_test = test_df[TARGET_COLUMN]

    # 3. Build the preprocessing pipeline
    preprocessor = build_preprocessor()

    # 4. Fit ONLY on training data
    X_train_processed = preprocessor.fit_transform(X_train)

    # 5. Transform test data using training parameters
    X_test_processed = preprocessor.transform(X_test)

    # 6. Validate the results
    train_values = (
        X_train_processed.data
        if issparse(X_train_processed)
        else X_train_processed
    )

    test_values = (
        X_test_processed.data
        if issparse(X_test_processed)
        else X_test_processed
    )

    assert np.isfinite(train_values).all()
    assert np.isfinite(test_values).all()

    assert X_train_processed.shape[0] == len(y_train)
    assert X_test_processed.shape[0] == len(y_test)
    assert X_train_processed.shape[1] == X_test_processed.shape[1]

    print("Preprocessing completed successfully!")
    print("Train shape:", X_train_processed.shape)
    print("Test shape:", X_test_processed.shape)
    print("Train target shape:", y_train.shape)
    print("Test target shape:", y_test.shape)
    print("Missing values handled.")
    print("No NaN or infinite values.")
    print("Train/Test feature dimensions are consistent.")

