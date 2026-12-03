"""Run the relational SQL examples and demonstrate rollback, backup, and indexes."""

import re
from pathlib import Path
from sqlite3 import IntegrityError

from project.io import database, query

SQL = Path(__file__).with_name("sql")


def seed(work):
    with database(work / "source.db") as connection:
        for name in ("schema.sql", "seed.sql"):
            connection.executescript((SQL / name).read_text(encoding="utf-8"))


def sql_report(work):
    seed(work)
    sections = re.split(r"^-- (\w+)\n", (SQL / "queries.sql").read_text(encoding="utf-8"), flags=re.M)
    with database(work / "source.db") as connection:
        return {name: query(connection, sql) for name, sql in zip(sections[1::2], sections[2::2])}


def database_probe(work):
    seed(work)
    with database(work / "source.db") as connection:
        plan = query(connection, "EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id=?", ("C1",))
    try:
        with database(work / "source.db") as connection:
            connection.execute("INSERT INTO orders VALUES ('O-test', 'C1', '2025-01-03T00:00:00Z', 'completed')")
            connection.execute("INSERT INTO order_items VALUES ('O-test', 1, 'missing', 1, 500)")
    except IntegrityError:
        with database(work / "source.db") as connection, database(work / "source-backup.db") as backup:
            connection.backup(backup)
            restored = query(backup, "SELECT COUNT(*) AS orders FROM orders")[0]
            rolled_back = connection.execute("SELECT 1 FROM orders WHERE order_id='O-test'").fetchone() is None
    else:
        raise RuntimeError("foreign key failure was expected")
    return {"plan": plan, "restored": restored, "rolled_back": rolled_back}
