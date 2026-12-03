
from pathlib import Path
import pandas as pd

# Load the existing training dataset
train_df = pd.read_csv("data/ml/train.csv")

# Sort orders chronologically
train_df["order_purchase_timestamp"] = pd.to_datetime(
    train_df["order_purchase_timestamp"]
)

train_df = train_df.sort_values(
    ["order_purchase_timestamp", "order_id"]
).reset_index(drop=True)

# Calculate the chronological 80% cutoff
cutoff_index = int(len(train_df) * 0.80)
cutoff_date = train_df.loc[
    cutoff_index, "order_purchase_timestamp"
]

# Keep orders with the same timestamp together
internal_train = train_df[
    train_df["order_purchase_timestamp"] < cutoff_date
].copy()

validation = train_df[
    train_df["order_purchase_timestamp"] >= cutoff_date
].copy()

# Save the two datasets
output_dir = Path("data/ml")
output_dir.mkdir(parents=True, exist_ok=True)

internal_train.to_csv(
    output_dir / "internal_train.csv", index=False
)

validation.to_csv(
    output_dir / "validation.csv", index=False
)

# Display results
print("Temporal Train/Validation split completed!")

print(f"\nCutoff date: {cutoff_date}")

for name, df in [
    ("INTERNAL TRAIN", internal_train),
    ("VALIDATION", validation),
]:
    print(f"\n{name}")
    print(f"Total orders: {len(df)}")
    print(f"Late orders: {df['is_late_delivery'].sum()}")
    print(
        f"Late percentage: "
        f"{df['is_late_delivery'].mean() * 100:.2f}%"
    )

print("\nSaved:")
print(output_dir / "internal_train.csv")
print(output_dir / "validation.csv")

# Verify the temporal split
assert len(internal_train) + len(validation) == len(train_df)
assert (
    internal_train["order_purchase_timestamp"].max()
    < validation["order_purchase_timestamp"].min()
)

print("\nAll temporal split checks passed!")
