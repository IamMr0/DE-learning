{{ config(materialized='view') }}

select order_date, count(distinct order_id) as completed_orders, sum(sales_cents) as gross_sales_cents
from {{ ref('fct_order_lines') }}
where status = 'completed'
group by order_date
