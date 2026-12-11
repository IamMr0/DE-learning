"""Compare fact movement with dimension replication in a local Spark teaching model."""

from collections import Counter
from pathlib import Path
from zlib import crc32

from project.events import profile_events
from project.io import FIXTURES, csv_rows, database


def partition(key, workers):
    return crc32(key.encode("utf-8")) % workers


def compare(keys, catalog, workers):
    shuffle = [Counter() for _ in range(workers)]
    broadcast = [Counter() for _ in range(workers)]
    dimension_shards = [{} for _ in range(workers)]
    dimension_copies = [catalog.copy() for _ in range(workers)]
    for product, category in catalog.items():
        dimension_shards[partition(product, workers)][product] = category
    moved = 0
    for index, product in enumerate(keys):
        origin = index % workers
        receiver = partition(product, workers)
        shuffle[receiver][dimension_shards[receiver][product]] += 1
        broadcast[origin][dimension_copies[origin][product]] += 1
        moved += origin != receiver
    return sum(shuffle, Counter()), sum(broadcast, Counter()), moved


def run(work: Path) -> dict:
    catalog = {row["product_id"]: row["category"] for row in csv_rows(FIXTURES / "products.csv")}
    events = profile_events(FIXTURES / "events.jsonl")["events"]
    base = [event["product_id"] for event in events] + ["P1"] * 10
    workers = 4
    without_notebooks = {key: category for key, category in catalog.items() if key != "P2"}
    try:
        compare(base, without_notebooks, workers)
    except KeyError as error:
        if error.args != ("P2",):
            raise
    else:
        raise RuntimeError("join did not detect the missing dimension key")

    rows = []
    with database(work / "joins.db") as conn:
        conn.executescript("""
            CREATE TABLE products (id TEXT PRIMARY KEY, category TEXT);
            CREATE TABLE clicks (product_id TEXT);
            CREATE TABLE result (repeat_count INTEGER, category TEXT, views INTEGER,
                PRIMARY KEY (repeat_count, category));
        """)
        conn.executemany("INSERT INTO products VALUES (?, ?)", catalog.items())
        for repeats in (100, 1000):
            keys = base * repeats
            shuffled, replicated, moved = compare(keys, catalog, workers)
            conn.execute("DELETE FROM clicks")
            conn.executemany("INSERT INTO clicks VALUES (?)", [(key,) for key in keys])
            reference = dict(conn.execute("""
                SELECT category, COUNT(*) FROM clicks JOIN products ON product_id=id GROUP BY category
            """))
            if shuffled != reference or replicated != reference or sum(reference.values()) != len(keys):
                raise RuntimeError("join results disagree with SQLite reference")
            conn.executemany("INSERT INTO result VALUES (?, ?, ?)", [
                (repeats, category, count) for category, count in reference.items()
            ])
            rows.append([len(keys), reference["Electronics"], reference["Stationery"],
                         moved, len(catalog) * workers])
    return {
        "title": "Shuffle and broadcast joins",
        "summary": "Local Spark plan simulation. Both strategies agree with SQL after restoring the missing P2 dimension key.",
        "columns": ["Click rows", "Electronics", "Stationery", "Shuffled fact rows", "Broadcast dimension rows"],
        "rows": rows,
    }
