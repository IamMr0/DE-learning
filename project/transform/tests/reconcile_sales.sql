with expected as (
    select (orders.ordered_at::timestamptz at time zone 'UTC')::date as order_date,
           count(distinct orders.order_id) as completed_orders,
           sum(items.quantity * items.unit_price_cents::bigint) as gross_sales_cents
    from {{ source('retail', 'orders') }} as orders
    join {{ source('retail', 'order_items') }} as items using (order_id)
    where orders.status = 'completed'
    group by 1
)
select coalesce(expected.order_date, actual.order_date) as order_date
from expected full outer join {{ ref('daily_sales') }} as actual using (order_date)
where expected.completed_orders is distinct from actual.completed_orders
   or expected.gross_sales_cents is distinct from actual.gross_sales_cents
