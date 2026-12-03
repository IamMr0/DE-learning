{{ config(materialized='incremental', unique_key='line_id', incremental_strategy='delete+insert') }}

select
    items.line_id,
    items.order_id,
    items.product_id,
    orders.order_date,
    orders.status,
    items.quantity,
    items.quantity * items.unit_price_cents::bigint as sales_cents
from {{ ref('stg_order_items') }} as items
join {{ ref('stg_orders') }} as orders using (order_id)
{% if is_incremental() and var('reprocess_from', none) is not none %}
where orders.order_date >= '{{ var("reprocess_from") }}'::date
{% endif %}
