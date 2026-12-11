"""Build historical retail city totals and reject a fact without dimension history."""

from pathlib import Path

from project import batch
from project.io import DATES, database, query
from project.warehouse import build_warehouse

CITY_TOTALS = """
SELECT fact.date, customer.city, SUM(fact.sales_cents) AS gross_sales_cents
FROM fact_order_line AS fact JOIN dim_customer AS customer USING (customer_key)
WHERE fact.status = 'completed'
GROUP BY fact.date, customer.city ORDER BY fact.date, customer.city
"""


def run(work: Path) -> dict:
    for day in DATES:
        batch.extract(work, day)
        batch.publish(work, day)
    baseline = build_warehouse(work)
    path = work / "retail.db"
    with database(path) as connection:
        ordered_at = connection.execute("SELECT ordered_at FROM order_lines WHERE order_id = 'O1'").fetchone()[0]
        connection.execute("UPDATE order_lines SET ordered_at = '2024-12-31T12:00:00+00:00' WHERE order_id = 'O1'")
    try:
        build_warehouse(work)
    except RuntimeError as error:
        if str(error) != "dimension join lost order lines":
            raise
    else:
        raise RuntimeError("the unmatched historical fact was accepted")

    with database(path) as connection:
        if query(connection, CITY_TOTALS) != baseline:
            raise RuntimeError("the failed build changed the published warehouse")
        connection.execute("UPDATE order_lines SET ordered_at = ? WHERE order_id = 'O1'", (ordered_at,))

    recovered = build_warehouse(work)
    if recovered != baseline:
        raise RuntimeError("restoring the timestamp did not recover the warehouse")

    return {
        "title": "Attribute retail sales to a historical city",
        "summary": "A simulated order before customer history failed the dimension join. Restoring its timestamp recovered the build.",
        "columns": ["UTC day", "City at order time", "Sales (cents)"],
        "rows": [[row["date"], row["city"], row["gross_sales_cents"]] for row in recovered],
    }
