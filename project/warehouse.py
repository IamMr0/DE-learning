"""Build SCD type 2 dimensions and an order-line fact from the local batch output."""

from collections import defaultdict

from project.ingest import catalog_snapshot
from project.io import FIXTURES, csv_rows, database, parse_utc, query

DIMENSION_SCHEMA = """
CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INTEGER PRIMARY KEY, customer_id TEXT NOT NULL, city TEXT NOT NULL,
    valid_from TEXT NOT NULL, valid_to TEXT,
    UNIQUE(customer_id, valid_from), CHECK (valid_to IS NULL OR valid_from < valid_to)
);
CREATE TABLE IF NOT EXISTS dim_product (
    product_id TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dim_date (date TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS fact_order_line (
    order_id TEXT NOT NULL, line_number INTEGER NOT NULL, date TEXT NOT NULL REFERENCES dim_date(date),
    customer_key INTEGER NOT NULL REFERENCES dim_customer(customer_key),
    product_id TEXT NOT NULL REFERENCES dim_product(product_id),
    quantity INTEGER NOT NULL, sales_cents INTEGER NOT NULL, status TEXT NOT NULL,
    PRIMARY KEY (order_id, line_number)
);
"""


def customer_versions(rows):
    customers = defaultdict(list)
    for row in rows:
        customers[row["customer_id"]].append((parse_utc(row["updated_at"]).isoformat(), row["city"]))
    versions = []
    for customer_id, history in sorted(customers.items()):
        ordered = sorted(history)
        timestamps = [timestamp for timestamp, _ in ordered]
        if len(timestamps) != len(set(timestamps)):
            raise ValueError(f"conflicting customer history for {customer_id}")
        for index, (valid_from, city) in enumerate(ordered):
            valid_to = timestamps[index + 1] if index + 1 < len(ordered) else None
            versions.append((len(versions) + 1, customer_id, city, valid_from, valid_to))
    return versions


def build_warehouse(work):
    versions = customer_versions(csv_rows(FIXTURES / "customers.csv"))
    products = [(row["product_id"], row["name"], row["category"]) for row in catalog_snapshot(work)]
    with database(work / "retail.db") as connection:
        connection.executescript(DIMENSION_SCHEMA)
        connection.execute("BEGIN IMMEDIATE")
        for table in ("fact_order_line", "dim_customer", "dim_product", "dim_date"):
            connection.execute(f"DELETE FROM {table}")
        connection.executemany("INSERT INTO dim_customer VALUES (?, ?, ?, ?, ?)", versions)
        connection.executemany("INSERT INTO dim_product VALUES (?, ?, ?)", products)
        connection.execute("INSERT INTO dim_date SELECT DISTINCT date FROM order_lines")
        connection.execute("""
            INSERT INTO fact_order_line
            SELECT row.order_id, row.line_number, row.date, customer.customer_key,
                   row.product_id, row.quantity, row.quantity * row.unit_price_cents, row.status
            FROM order_lines AS row
            JOIN dim_customer AS customer
              ON row.customer_id = customer.customer_id AND row.ordered_at >= customer.valid_from
             AND (row.ordered_at < customer.valid_to OR customer.valid_to IS NULL)
        """)
        counts = query(connection, """
            SELECT (SELECT COUNT(*) FROM order_lines) AS input,
                   (SELECT COUNT(*) FROM fact_order_line) AS facts
        """)[0]
        if counts["input"] != counts["facts"]:
            raise RuntimeError("dimension join lost order lines")
        return query(connection, """
            SELECT fact.date, customer.city, SUM(fact.sales_cents) AS gross_sales_cents
            FROM fact_order_line AS fact JOIN dim_customer AS customer USING (customer_key)
            WHERE fact.status = 'completed'
            GROUP BY fact.date, customer.city ORDER BY fact.date, customer.city
        """)
