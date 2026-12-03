import duckdb

con = duckdb.connect(
    "data/warehouse/ecommerce.duckdb",
    read_only=True
)

query = """
SELECT
    DATE_TRUNC('month', order_purchase_timestamp) AS purchase_month,
    COUNT(*) AS total_orders,
    SUM(is_late_delivery) AS late_orders,
    COUNT(*) - SUM(is_late_delivery) AS on_time_orders,
    ROUND(100.0 * AVG(is_late_delivery), 2) AS late_percentage
FROM ml_late_delivery_features
GROUP BY 1
ORDER BY 1
"""

result = con.execute(query).df()

print(result.to_string(index=False))

con.close()
