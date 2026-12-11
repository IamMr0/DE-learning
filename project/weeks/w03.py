"""Serve daily retail sales and expose the cost of counting at the wrong grain."""

from pathlib import Path

from project.foundations import sql_report
from project.io import database


def run(work: Path) -> dict:
    results = sql_report(work)
    with database(work / "source.db", read_only=True) as connection:
        joined_rows = dict(connection.execute("""
            SELECT SUBSTR(o.ordered_at, 1, 10) AS date, COUNT(*)
            FROM orders AS o JOIN order_items AS i USING (order_id)
            WHERE o.status = 'completed'
            GROUP BY date
        """).fetchall())

    rows = [[day["date"], joined_rows[day["date"]], day["completed_orders"], day["gross_sales_cents"],
             day["gross_sales_cents"] / day["completed_orders"]]
            for day in results["daily_sales"]]
    inactive = [row["customer_id"] for row in results["preserve_customers_without_orders"] if not row["orders"]]
    if not any(joined > orders for _, joined, orders, _, _ in rows) or inactive != ["C3"]:
        raise RuntimeError("SQL grain and outer join checks failed")
    trailing = results["seven_day_sum"][-1]["trailing_cents"]
    if trailing != sum(row["gross_sales_cents"] for row in results["daily_sales"]):
        raise RuntimeError("trailing window does not reconcile")

    return {
        "title": "Retail sales at order grain",
        "summary": f"COUNT(*) after the join overstates order counts. The customer left join retains {inactive[0]} with zero orders.",
        "columns": ["UTC day", "Joined lines", "Completed orders", "Sales (cents)", "Average order (cents)"],
        "rows": rows,
    }
