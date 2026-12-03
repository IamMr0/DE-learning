-- Run as the local lab database owner after init.sql.
DO $$ BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'de_lab_bi_reader') THEN
        CREATE ROLE de_lab_bi_reader NOLOGIN;
    END IF;
END $$;

CREATE SCHEMA IF NOT EXISTS retail_serving;
CREATE OR REPLACE VIEW retail_serving.daily_sales AS
SELECT substr(o.ordered_at, 1, 10) AS date,
       count(DISTINCT o.order_id) AS completed_orders,
       sum(i.quantity * cast(i.unit_price_cents AS bigint)) AS gross_sales_cents
FROM retail_source.orders AS o JOIN retail_source.order_items AS i USING (order_id)
WHERE status = 'completed'
GROUP BY 1;

REVOKE ALL ON SCHEMA retail_source FROM de_lab_bi_reader;
GRANT USAGE ON SCHEMA retail_serving TO de_lab_bi_reader;
GRANT SELECT ON retail_serving.daily_sales TO de_lab_bi_reader;
SET ROLE de_lab_bi_reader;
SELECT * FROM retail_serving.daily_sales ORDER BY date;

DO $$ BEGIN
    BEGIN
        PERFORM customer_id FROM retail_source.customers;
        RAISE EXCEPTION 'raw customer query should be denied';
    EXCEPTION WHEN insufficient_privilege THEN
        RAISE NOTICE 'raw access correctly denied';
    END;
    IF has_table_privilege('retail_serving.daily_sales', 'INSERT') THEN
        RAISE EXCEPTION 'BI reader should not have write privileges';
    END IF;
END $$;
RESET ROLE;
