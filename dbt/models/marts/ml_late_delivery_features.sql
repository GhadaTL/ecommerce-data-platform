with orders as (
    select
        order_id,
        order_purchase_timestamp,
        order_approved_at,
        order_estimated_delivery_date,
        customer_state,
        order_delivered_customer_date
    from {{ ref('int_orders_enriched') }}
    where order_status = 'delivered'
      and order_approved_at is not null
      and order_delivered_customer_date is not null
      and order_estimated_delivery_date is not null
),

order_features as (
    select
        order_id,
        count(*) as num_items,
        count(distinct seller_id) as num_sellers,
        count(distinct product_category_name) as num_categories,
        sum(price) as total_price,
        sum(freight_value) as total_freight,
        avg(product_weight_g) as avg_product_weight
    from {{ ref('int_order_items_enriched') }}
    group by order_id
)

select
    o.order_id,
    o.order_purchase_timestamp, -- Metadata for temporal train/test split

    -- Features available at prediction time
    extract(hour from o.order_purchase_timestamp) as purchase_hour,
    dayofweek(o.order_purchase_timestamp) as purchase_day_of_week,
    extract(month from o.order_purchase_timestamp) as purchase_month,

    date_diff(
        'hour',
        o.order_purchase_timestamp,
        o.order_approved_at
    ) as purchase_to_approval_hours,

    date_diff(
        'day',
        cast(o.order_purchase_timestamp as date),
        cast(o.order_estimated_delivery_date as date)
    ) as estimated_delivery_days,

    o.customer_state,

    oi.num_items,
    oi.num_sellers,
    oi.num_categories,
    oi.total_price,
    oi.total_freight,
    oi.avg_product_weight,

    -- Target: used only as the prediction label
    case
        when o.order_delivered_customer_date
             > o.order_estimated_delivery_date
        then 1
        else 0
    end as is_late_delivery

from orders o
inner join order_features oi
    on o.order_id = oi.order_id
