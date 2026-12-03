
import mlflow
import pandas as pd

# 1. Connect to MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")

# 2. Load the saved model
model_uri = (
    "models:/m-8ac63f328490433d8338c3e7d2abf29d"
)

loaded_model = mlflow.sklearn.load_model(model_uri)

print("Model loaded successfully!")

# 3. Load one validation example
validation_df = pd.read_csv("data/ml/validation.csv")

excluded_columns = [
    "order_id",
    "order_purchase_timestamp",
    "is_late_delivery",
]

X_validation = validation_df.drop(columns=excluded_columns)

sample = X_validation.iloc[[0]]

# 4. Make a prediction
prediction = loaded_model.predict(sample)
probability = loaded_model.predict_proba(sample)[:, 1]

print("Prediction:", prediction[0])
print("Probability of late delivery:", probability[0])
