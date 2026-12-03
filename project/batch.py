"""Extract, validate, and publish one fixed UTC business date."""

import json
import logging
import re
from collections import Counter
from datetime import date, datetime, timezone
from uuid import uuid4

from project.ingest import catalog_snapshot
from project.io import (
    FIXTURES, atomic_write, csv_rows, database, json_lines, json_text, parse_utc, query, sha256_hex,
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS order_lines (
    date TEXT NOT NULL, order_id TEXT NOT NULL, line_number INTEGER NOT NULL,
    customer_id TEXT NOT NULL, product_id TEXT NOT NULL, status TEXT NOT NULL,
    ordered_at TEXT NOT NULL, quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0),
    PRIMARY KEY (order_id, line_number)
);
CREATE INDEX IF NOT EXISTS order_lines_date ON order_lines(date);
CREATE TABLE IF NOT EXISTS batch_runs (
    run_id TEXT PRIMARY KEY, date TEXT NOT NULL, finished_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('success', 'failed')),
    raw INTEGER, accepted INTEGER, duplicate INTEGER, rejected INTEGER
);
CREATE TABLE IF NOT EXISTS batch_rejects (
    date TEXT NOT NULL, row_number INTEGER NOT NULL, reason TEXT NOT NULL,
    PRIMARY KEY (date, row_number)
);
CREATE VIEW IF NOT EXISTS daily_sales AS
    SELECT date, COUNT(DISTINCT order_id) AS completed_orders,
           SUM(quantity * unit_price_cents) AS gross_sales_cents
    FROM order_lines WHERE status = 'completed' GROUP BY date;
"""


def extract(work, logical_date, source=FIXTURES / "order_lines.csv"):
    logical_date = date.fromisoformat(logical_date).isoformat()
    rows = [row for row in csv_rows(source) if parse_utc(row["ordered_at"]).date().isoformat() == logical_date]
    payload = json_lines(rows)
    digest = sha256_hex(payload.encode("utf-8"))
    partition = work / "raw" / logical_date
    atomic_write(partition / f"{digest}.jsonl", payload)
    manifest = {"date": logical_date, "rows": len(rows), "sha256": digest, "source": source.name}
    atomic_write(partition / "manifest.json", json_text(manifest) + "\n")
    return manifest


def read_partition(work, logical_date):
    logical_date = date.fromisoformat(logical_date).isoformat()
    partition = work / "raw" / logical_date
    manifest = json.loads((partition / "manifest.json").read_text(encoding="utf-8"))
    expected_hash = manifest["sha256"]
    if manifest["date"] != logical_date or not re.fullmatch("[0-9a-f]{64}", expected_hash):
        raise ValueError("invalid manifest")
    payload = (partition / f"{expected_hash}.jsonl").read_bytes()
    if sha256_hex(payload) != expected_hash:
        raise ValueError("raw partition checksum mismatch")
    rows = [json.loads(line) for line in payload.splitlines()]
    if len(rows) != manifest["rows"]:
        raise ValueError("raw partition row count mismatch")
    return rows


def validate_rows(rows, logical_date, catalog=None):
    accepted = {}
    orders = {}
    rejected = []
    duplicates = 0
    customers = {row["customer_id"] for row in csv_rows(FIXTURES / "customers.csv")}
    if catalog is None:
        catalog = csv_rows(FIXTURES / "products.csv")
    products = {row["product_id"] for row in catalog}
    for row_number, row in enumerate(rows, start=1):
        try:
            ordered_at = parse_utc(row["ordered_at"])
            if ordered_at.date().isoformat() != logical_date:
                raise ValueError("row belongs to a different date")
            order = row["order_id"]
            line_number = int(row["line_number"])
            quantity = int(row["quantity"])
            if not order or not (1 <= line_number <= 1_000_000 and 1 <= quantity <= 1_000_000):
                raise ValueError("missing order ID or invalid line number or quantity")
            if row["customer_id"] not in customers or row["product_id"] not in products:
                raise ValueError("unknown customer or product")
            if row["status"] not in {"completed", "cancelled"}:
                raise ValueError("invalid order status")
            header = (row["customer_id"], row["status"], ordered_at.isoformat())
            if order in orders and orders[order] != header:
                raise ValueError("order header conflicts across lines")
            if not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,2})?", row["unit_price"]):
                raise ValueError("invalid nonnegative price")
            whole, _, fractional = row["unit_price"].partition(".")
            cents = int(whole) * 100 + int(fractional.ljust(2, "0"))
            record = (
                logical_date, order, line_number, row["customer_id"], row["product_id"],
                row["status"], ordered_at.isoformat(), quantity, cents,
            )
            key = (order, line_number)
            if key in accepted:
                if accepted[key] != record:
                    raise ValueError("conflicting duplicate business key")
                duplicates += 1
            else:
                accepted[key] = record
                orders[order] = header
        except (KeyError, TypeError, ValueError) as error:
            rejected.append((logical_date, row_number, str(error)))
    return list(accepted.values()), rejected, duplicates


def publish(work, logical_date, fail=False):
    logical_date = date.fromisoformat(logical_date).isoformat()
    run_id = uuid4().hex
    path = work / "retail.db"
    with database(path) as connection:
        connection.executescript(SCHEMA)
    try:
        rows = read_partition(work, logical_date)
        accepted, rejected, duplicates = validate_rows(rows, logical_date, catalog_snapshot(work))
        counts = (len(rows), len(accepted), duplicates, len(rejected))
        with database(path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("DELETE FROM order_lines WHERE date = ?", (logical_date,))
            connection.execute("DELETE FROM batch_rejects WHERE date = ?", (logical_date,))
            connection.executemany("INSERT INTO order_lines VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", accepted)
            connection.executemany("INSERT INTO batch_rejects VALUES (?, ?, ?)", rejected)
            if fail:
                raise RuntimeError("simulated failure before publish commit")
            connection.execute(
                "INSERT INTO batch_runs VALUES (?, ?, ?, 'success', ?, ?, ?, ?)",
                (run_id, logical_date, datetime.now(timezone.utc).isoformat(), *counts),
            )
    except Exception:
        with database(path) as connection:
            connection.execute(
                "INSERT INTO batch_runs (run_id, date, finished_at, status) VALUES (?, ?, ?, 'failed')",
                (run_id, logical_date, datetime.now(timezone.utc).isoformat()),
            )
        logging.error(json_text({"run_id": run_id, "date": logical_date, "status": "failed"}))
        raise
    report = dict(zip(("raw", "accepted", "duplicate", "rejected"), counts))
    report.update(run_id=run_id, date=logical_date, status="success")
    logging.info(json_text(report))
    return report


def sales(work):
    with database(work / "retail.db", read_only=True) as connection:
        return query(connection, "SELECT * FROM daily_sales ORDER BY date")


def reconcile(work, logical_date):
    """Recompute totals in Python from the verified raw partition."""
    logical_date = date.fromisoformat(logical_date).isoformat()
    rows, _, _ = validate_rows(read_partition(work, logical_date), logical_date, catalog_snapshot(work))
    completed = {row[1] for row in rows if row[5] == "completed"}
    gross = sum(row[7] * row[8] for row in rows if row[5] == "completed")
    actual = next((row for row in sales(work) if row["date"] == logical_date), None)
    expected = {"date": logical_date, "completed_orders": len(completed), "gross_sales_cents": gross}
    if actual is None and not completed:
        return expected
    if actual != expected:
        raise RuntimeError(f"sales reconciliation failed for {logical_date}: {actual} != {expected}")
    return expected


def reject_counts(work):
    with database(work / "retail.db") as connection:
        return dict(Counter(row["date"] for row in connection.execute("SELECT date FROM batch_rejects")))
