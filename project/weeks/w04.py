"""Verify retail constraints, transaction rollback, and restoration in SQLite."""

from pathlib import Path
from sqlite3 import IntegrityError

from project.foundations import database_probe
from project.io import database, query


def totals(path):
    with database(path, read_only=True) as connection:
        return query(connection, """
            SELECT COUNT(DISTINCT o.order_id) AS orders,
                   SUM(CASE WHEN o.status = 'completed' THEN i.quantity * i.unit_price_cents ELSE 0 END) AS cents
            FROM orders AS o LEFT JOIN order_items AS i USING (order_id)
        """)[0]


def run(work: Path) -> dict:
    probe = database_probe(work)
    source = work / "source.db"
    backup = work / "source-backup.db"
    before = totals(source)
    try:
        with database(source) as connection:
            connection.execute("INSERT INTO customers SELECT * FROM customers WHERE customer_id = 'C1'")
    except IntegrityError as error:
        if error.sqlite_errorname != "SQLITE_CONSTRAINT_PRIMARYKEY":
            raise
        duplicate = error.sqlite_errorname
    else:
        raise RuntimeError("the duplicate primary key was accepted")

    restored = totals(backup)
    if not probe["rolled_back"] or totals(source) != before or restored != before:
        raise RuntimeError("source and restored snapshots differ after rollback")

    return {
        "title": "Restore the retail source after rejected writes",
        "summary": "SQLite rejects a duplicate customer and rolls back an order whose line violates a foreign key.",
        "columns": ["Check", "Observed"],
        "rows": [["Duplicate customer", duplicate], ["Partial order", "Rolled back"],
                 ["Restored orders", restored["orders"]], ["Restored completed sales (cents)", restored["cents"]],
                 ["Customer lookup plan", probe["plan"][0]["detail"]]],
    }
