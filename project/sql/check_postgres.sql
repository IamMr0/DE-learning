SET search_path TO retail_source;

DO $$
DECLARE daily_totals bigint[];
BEGIN
    SELECT array_agg(cents ORDER BY date) INTO daily_totals
    FROM (
        SELECT substr(o.ordered_at, 1, 10) AS date,
               sum(i.quantity * cast(i.unit_price_cents AS bigint)) AS cents
        FROM orders AS o JOIN order_items AS i USING (order_id)
        WHERE o.status = 'completed'
        GROUP BY 1
    ) AS by_day;
    IF daily_totals IS DISTINCT FROM ARRAY[3000, 3250]::bigint[] THEN
        RAISE EXCEPTION 'unexpected daily totals %', daily_totals;
    END IF;
END $$;
