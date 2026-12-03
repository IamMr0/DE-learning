"""Read a normalized PostgreSQL snapshot and turn it into a batch input."""

import argparse
import csv
import os
from io import StringIO
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from project.batch import extract
from project.io import DATES, atomic_write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=Path(".lab/postgres"))
    args = parser.parse_args()
    with psycopg.connect(
        host="127.0.0.1", port=5433, dbname="retail", user="retail",
        password=os.environ.get("DE_LAB_POSTGRES_PASSWORD", "local-learning-only"),
        row_factory=dict_row, connect_timeout=5,
    ) as connection:
        rows = connection.execute("""
            SELECT orders.order_id, items.line_number, orders.customer_id, items.product_id,
                   orders.ordered_at, orders.status, items.quantity, items.unit_price_cents
            FROM retail_source.orders AS orders
            JOIN retail_source.order_items AS items USING (order_id)
            ORDER BY orders.ordered_at, orders.order_id, items.line_number
        """).fetchall()
    header = ["order_id", "line_number", "customer_id", "product_id",
              "ordered_at", "status", "quantity", "unit_price"]
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=header)
    writer.writeheader()
    for row in rows:
        whole, fraction = divmod(row.pop("unit_price_cents"), 100)
        writer.writerow({**row, "unit_price": f"{whole}.{fraction:02}"})
    filename = args.work / "postgres_order_lines.csv"
    atomic_write(filename, output.getvalue())
    for logical_date in DATES:
        print(extract(args.work, logical_date, filename))


if __name__ == "__main__":
    main()
