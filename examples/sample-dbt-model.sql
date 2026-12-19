-- Illustrative Gold-Layer Mart Pattern (Built in marts_staging before WAP promotion)
{{ config(materialized='table') }}

WITH delivered_orders AS (
    SELECT
        order_date,
        city,
        COUNT(*) AS orders,
        SUM(CASE WHEN is_delivered THEN 1 ELSE 0 END) AS delivered_orders,
        ROUND(SUM(net_payable), 2) AS gmv,
        ROUND(AVG(delivery_time_min), 1) AS avg_delivery_min
    FROM {{ ref('fct_orders') }}
    GROUP BY 1, 2
)

SELECT
    order_date,
    city,
    orders,
    delivered_orders,
    gmv,
    avg_delivery_min,
    ROUND(delivered_orders * 1.0 / NULLIF(orders, 0), 4) AS fulfillment_rate
FROM delivered_orders
ORDER BY order_date, city
