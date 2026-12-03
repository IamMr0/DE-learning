-- daily_sales
SELECT SUBSTR(o.ordered_at, 1, 10) AS date,
       COUNT(DISTINCT o.order_id) AS completed_orders,
       SUM(i.quantity * CAST(i.unit_price_cents AS bigint)) AS gross_sales_cents
FROM orders AS o JOIN order_items AS i USING (order_id)
WHERE o.status = 'completed'
GROUP BY 1 ORDER BY 1;

-- preserve_customers_without_orders
SELECT c.customer_id, COUNT(o.order_id) AS orders
FROM customers AS c LEFT JOIN orders AS o USING (customer_id)
GROUP BY c.customer_id ORDER BY c.customer_id;

-- latest_order_per_customer
WITH ranked AS (
    SELECT order_id, customer_id, ordered_at,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY ordered_at DESC, order_id DESC) AS row_num
    FROM orders
)
SELECT order_id, customer_id, ordered_at FROM ranked WHERE row_num = 1 ORDER BY customer_id;

-- seven_day_sum
WITH retail_days AS (
    SELECT SUBSTR(o.ordered_at, 1, 10) AS date,
           SUM(i.quantity * CAST(i.unit_price_cents AS bigint)) AS cents
    FROM orders AS o JOIN order_items AS i USING (order_id)
    WHERE o.status = 'completed' GROUP BY 1
)
SELECT c.date, COALESCE(r.cents, 0) AS sales_cents,
       SUM(COALESCE(r.cents, 0)) OVER (ORDER BY c.date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS trailing_cents
FROM calendar AS c LEFT JOIN retail_days AS r ON c.date = r.date ORDER BY c.date;

-- join_fanout
SELECT COUNT(*) AS joined_rows, COUNT(DISTINCT o.order_id) AS orders
FROM orders AS o JOIN order_items AS i USING (order_id);
