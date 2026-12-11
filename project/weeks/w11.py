"""Measure cache staleness and source fallback for the retail catalog."""

from pathlib import Path

from project.distributed import cache_lookup
from project.io import FIXTURES, csv_rows, database


def run(work: Path) -> dict:
    path = work / "catalog.db"
    catalog = csv_rows(FIXTURES / "products.csv")
    with database(path) as conn:
        conn.execute("CREATE TABLE catalog (id TEXT PRIMARY KEY, name TEXT, revision INTEGER)")
        conn.executemany("INSERT INTO catalog VALUES (?, ?, 1)", [
            (row["product_id"], row["name"]) for row in catalog
        ])

    def fetch(key):
        with database(path, read_only=True) as conn:
            row = conn.execute("SELECT name, revision FROM catalog WHERE id=?", (key,)).fetchone()
        return tuple(row)

    clock = 0
    lookup = cache_lookup(fetch, lambda: clock, ttl=5)
    rows = []

    def record(stage):
        (name, revision), hit = lookup("P1")
        rows.append([stage, clock, name, revision, "hit" if hit else "source"])

    record("Cold read")
    with database(path) as conn:
        conn.execute("UPDATE catalog SET name=?, revision=2 WHERE id='P1'", ("Travel headphones",))
    clock = 4
    record("Stale read")
    clock = 5
    record("TTL expiry")
    lookup = cache_lookup(fetch, lambda: clock, ttl=5)
    record("Cache process replaced")
    if [row[3:] for row in rows] != [[1, "source"], [1, "hit"], [2, "source"], [2, "source"]]:
        raise RuntimeError("cache recovery did not return the durable catalog revision")
    return {
        "title": "Catalog cache expiry",
        "summary": "A clock-controlled cache simulation serves a stale revision until TTL expiry, then reloads from SQLite.",
        "columns": ["Probe", "Clock (s)", "P1 display name", "Revision", "Read from"],
        "rows": rows,
    }
