"""Read-only reports and a retry-safe mock operational destination."""

from datetime import datetime, timezone
from html import escape
from uuid import uuid4

from project.io import atomic_write, database, query

SYNC_SCHEMA = """
CREATE TABLE IF NOT EXISTS crm_segment (
    external_id TEXT PRIMARY KEY, segment TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS suppressed_customers (customer_id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS privacy_audit (
    request_id TEXT PRIMARY KEY, removed INTEGER NOT NULL, recorded_at TEXT NOT NULL
);
"""


def report_rows(work, date=None, category=None):
    with database(work / "retail.db", read_only=True) as connection:
        if category is None:
            return query(connection, "SELECT * FROM daily_sales WHERE (? IS NULL OR date=?) ORDER BY date",
                         (date, date))
        return query(connection, """
            SELECT line.date, COUNT(DISTINCT line.order_id) AS completed_orders,
                   SUM(line.quantity * line.unit_price_cents) AS gross_sales_cents
            FROM order_lines AS line JOIN dim_product AS product USING (product_id)
            WHERE line.status='completed' AND product.category=? AND (? IS NULL OR line.date=?)
            GROUP BY line.date ORDER BY line.date
        """, (category, date, date))


def render_report(work):
    rows = report_rows(work)
    latest = rows[-1]["date"] if rows else "Unavailable"
    cells = []
    for row in rows:
        whole, fraction = divmod(row["gross_sales_cents"], 100)
        cells.append(
            f"<tr><td>{escape(row['date'])}</td><td>{row['completed_orders']}</td>"
            f"<td>{whole}.{fraction:02}</td></tr>"
        )
    document = (
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Retail sales</title>'
        '<style>body{font:1.1rem system-ui;margin:3rem}th,td{padding:.5rem 1rem;text-align:left}</style>'
        f'<h1>Retail sales</h1><p>Latest sales date in view {escape(latest)}</p>'
        '<table><thead><tr><th>UTC date</th><th>Completed orders</th><th>Gross sales (USD)</th></tr>'
        f"</thead><tbody>{''.join(cells)}</tbody></table></html>"
    )
    target = work / "sales.html"
    atomic_write(target, document)
    return target


def sync_segment(work, fail=False):
    with database(work / "retail.db") as connection:
        connection.executescript(SYNC_SCHEMA)
        connection.execute("BEGIN IMMEDIATE")
        eligible = query(connection, """
            SELECT DISTINCT line.customer_id AS external_id, 'completed-order' AS segment
            FROM order_lines AS line
            WHERE status='completed' AND NOT EXISTS (
                SELECT 1 FROM suppressed_customers WHERE customer_id=line.customer_id
            )
            ORDER BY 1
        """)
        connection.execute("DELETE FROM crm_segment")
        for row in eligible:
            connection.execute("INSERT INTO crm_segment VALUES (:external_id, :segment)", row)
            if fail:
                raise RuntimeError("simulated failure before destination commit")
        return query(connection, "SELECT * FROM crm_segment ORDER BY external_id")


def suppress_customer(work, customer_id, request_id=None):
    request_id = request_id or uuid4().hex
    with database(work / "retail.db") as connection:
        connection.executescript(SYNC_SCHEMA)
        connection.execute("BEGIN IMMEDIATE")
        prior = connection.execute("SELECT removed FROM privacy_audit WHERE request_id=?", (request_id,)).fetchone()
        if prior:
            return {"request_id": request_id, "removed": prior["removed"]}
        connection.execute("INSERT OR IGNORE INTO suppressed_customers VALUES (?)", (customer_id,))
        removed = connection.execute("DELETE FROM crm_segment WHERE external_id=?", (customer_id,)).rowcount
        connection.execute(
            "INSERT INTO privacy_audit VALUES (?, ?, ?)",
            (request_id, removed, datetime.now(timezone.utc).isoformat()),
        )
    return {"request_id": request_id, "removed": removed}
