"""Apply a retail correction through a SQLite analogue of the dbt model graph."""

from pathlib import Path

from project.foundations import seed, sql_report
from project.io import DATES, database, query

MODEL_SCHEMA = """
CREATE VIEW staged_lines AS
SELECT i.order_id, i.line_number, SUBSTR(o.ordered_at, 1, 10) AS day, o.status,
       i.quantity * i.unit_price_cents AS cents
FROM orders o JOIN order_items i USING (order_id);

CREATE TABLE modeled_lines (
    order_id TEXT NOT NULL, line_number INTEGER NOT NULL, day TEXT NOT NULL,
    status TEXT NOT NULL, cents INTEGER NOT NULL,
    PRIMARY KEY (order_id, line_number)
);
"""

TOTALS = """
SELECT day, COUNT(DISTINCT order_id) AS orders, SUM(cents) AS cents
FROM modeled_lines WHERE status = 'completed'
GROUP BY day ORDER BY day
"""


def materialize(path, reprocess_from=None):
    with database(path) as connection:
        if reprocess_from is None:
            connection.execute("DELETE FROM modeled_lines")
        connection.execute("""
            INSERT INTO modeled_lines
            SELECT * FROM staged_lines WHERE ? IS NULL OR day >= ?
            ON CONFLICT (order_id, line_number) DO UPDATE SET
                day = excluded.day, status = excluded.status, cents = excluded.cents
        """, (reprocess_from, reprocess_from))
        return query(connection, TOTALS)


def run(work: Path) -> dict:
    seed(work)
    path = work / "source.db"
    with database(path) as connection:
        connection.executescript(MODEL_SCHEMA)
    baseline = materialize(path)
    with database(path) as connection:
        connection.execute("""
            UPDATE order_items SET unit_price_cents = 600
            WHERE order_id = 'O4' AND line_number = 2
        """)
    missed = materialize(path, "2025-01-03")
    recovered = materialize(path, DATES[1])
    replay = materialize(path, DATES[1])
    refreshed = materialize(path)
    source_totals = [{"day": row["date"], "orders": row["completed_orders"], "cents": row["gross_sales_cents"]}
                     for row in sql_report(work)["daily_sales"]]
    if (missed != baseline or recovered != replay or recovered != refreshed
            or recovered != source_totals or recovered[0] != baseline[0]
            or recovered[1]["cents"] - baseline[1]["cents"] != 100):
        raise RuntimeError("incremental correction diverged from the full refresh")

    return {
        "title": "Repair a missed retail model correction",
        "summary": "SQLite simulates the dbt staging-to-incremental dependency. Replaying Jan 2 matches a full refresh.",
        "columns": ["UTC day", "Initial cents", "Jan 3 window cents", "Jan 2 replay cents", "Full refresh cents"],
        "rows": [[base["day"], base["cents"], stale["cents"], fixed["cents"], full["cents"]]
                 for base, stale, fixed, full in zip(baseline, missed, recovered, refreshed)],
    }
