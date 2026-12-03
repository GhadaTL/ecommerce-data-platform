
from pathlib import Path

import duckdb

# 1. Connect to the existing DuckDB warehouse
con = duckdb.connect(
    "data/warehouse/ecommerce.duckdb",
    read_only=True
)

# 2. Identify the temporal cutoff (80% of the oldest orders)
cutoff_query = """
WITH ordered AS (
    SELECT
        order_purchase_timestamp,
        ROW_NUMBER() OVER (
            ORDER BY order_purchase_timestamp, order_id
        ) AS rn,
        COUNT(*) OVER () AS total_rows
    FROM ml_late_delivery_features
)
SELECT order_purchase_timestamp
FROM ordered
WHERE rn = CEIL(total_rows * 0.80)
"""

cutoff_date = con.execute(cutoff_query).fetchone()[0]

# 3. Create the two datasets
train_df = con.execute(
    """
    SELECT *
    FROM ml_late_delivery_features
    WHERE order_purchase_timestamp < ?
    ORDER BY order_purchase_timestamp, order_id
    """,
    [cutoff_date]
).df()

test_df = con.execute(
    """
    SELECT *
    FROM ml_late_delivery_features
    WHERE order_purchase_timestamp >= ?
    ORDER BY order_purchase_timestamp, order_id
    """,
    [cutoff_date]
).df()

con.close()

# 4. Save the datasets
output_dir = Path("data/ml")
output_dir.mkdir(parents=True, exist_ok=True)

train_path = output_dir / "train.csv"
test_path = output_dir / "test.csv"

train_df.to_csv(train_path, index=False)
test_df.to_csv(test_path, index=False)

# 5. Validate the split
assert len(train_df) + len(test_df) == 96456
assert train_df["is_late_delivery"].nunique() == 2
assert test_df["is_late_delivery"].nunique() == 2

print("Temporal split completed successfully!")
print(f"Cutoff date: {cutoff_date}")

for name, df in [("TRAIN", train_df), ("TEST", test_df)]:
    late = int(df["is_late_delivery"].sum())
    on_time = len(df) - late

    print(f"\n{name}")
    print(f"Total orders: {len(df)}")
    print(f"Late orders: {late}")
    print(f"On-time orders: {on_time}")
    print(f"Late percentage: {df['is_late_delivery'].mean() * 100:.2f}%")

print(f"\nSaved: {train_path}")
print(f"Saved: {test_path}")
