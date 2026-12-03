select
    order_id,
    line_number,
    order_id || ':' || line_number::text as line_id,
    product_id,
    quantity,
    unit_price_cents
from {{ source('retail', 'order_items') }}
