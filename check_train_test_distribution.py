import duckdb

con = duckdb.connect(
    "data/warehouse/ecommerce.duckdb",
    read_only=True
)

query = """
WITH ordered AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            ORDER BY order_purchase_timestamp, order_id
        ) AS rn,
        COUNT(*) OVER () AS total_rows
    FROM ml_late_delivery_features
),

cutoff AS (
    SELECT order_purchase_timestamp AS cutoff_date
    FROM ordered
    WHERE rn = CEIL(total_rows * 0.80)
)

SELECT
    CASE
        WHEN o.order_purchase_timestamp < c.cutoff_date
        THEN 'TRAIN'
        ELSE 'TEST'
    END AS dataset,

    COUNT(*) AS total_orders,
    SUM(is_late_delivery) AS late_orders,
    COUNT(*) - SUM(is_late_delivery) AS on_time_orders,

    ROUND(
        100.0 * AVG(is_late_delivery),
        2
    ) AS late_percentage

FROM ordered o
CROSS JOIN cutoff c
GROUP BY 1
ORDER BY 1 DESC
"""

print(con.execute(query).df().to_string(index=False))

print("\\nCutoff date:")
print(con.execute("""
    SELECT order_purchase_timestamp
    FROM (
        SELECT
            order_purchase_timestamp,
            ROW_NUMBER() OVER (
                ORDER BY order_purchase_timestamp, order_id
            ) AS rn,
            COUNT(*) OVER () AS total_rows
        FROM ml_late_delivery_features
    )
    WHERE rn = CEIL(total_rows * 0.80)
""").fetchone()[0])

con.close()
