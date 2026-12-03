select
    order_id,
    customer_id,
    (ordered_at::timestamptz at time zone 'UTC')::date as order_date,
    status
from {{ source('retail', 'orders') }}
