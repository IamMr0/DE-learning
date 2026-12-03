"""Compare CSV with partitioned Parquet using an equivalent DuckDB query."""

import argparse
import csv
import time
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from project.events import profile_events
from project.io import FIXTURES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=Path(".lab/formats"), type=Path)
    parser.add_argument("--repeat", default=1000, type=int)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    args.output.mkdir(parents=True, exist_ok=True)
    events = profile_events(FIXTURES / "events.jsonl")["events"]
    rows = [{"id": f'{event["event_id"]}-{day}-{index}', "product": event["product_id"], "day": day}
            for day in ("2025-01-01", "2025-01-02") for index in range(args.repeat) for event in events]
    csv_path = args.output / "events.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=["id", "product", "day"])
        writer.writeheader()
        writer.writerows(rows)

    files = []
    for day in ("2025-01-01", "2025-01-02"):
        partition = args.output / "parquet" / f"day={day}"
        partition.mkdir(parents=True, exist_ok=True)
        path = partition / "events.parquet"
        pq.write_table(pa.Table.from_pylist([{"id": row["id"], "product": row["product"]}
                                             for row in rows if row["day"] == day]), path)
        files.append(path)

    connection = duckdb.connect()
    csv_source = connection.read_csv(str(csv_path))
    parquet_source = connection.read_parquet([str(path) for path in files], hive_partitioning=True)
    results = []
    for source, size in ((csv_source, csv_path.stat().st_size),
                         (parquet_source, sum(path.stat().st_size for path in files))):
        filtered = source.filter("day = DATE '2025-01-01'")
        started = time.perf_counter()
        counts = filtered.aggregate("product, count(*) AS views", "product").order("product").fetchall()
        results.append(counts)
        print("bytes", size, "seconds", round(time.perf_counter() - started, 4), "counts", counts)
        print(filtered.explain())
    assert results[0] == results[1]

    # An additive column is compatible when the reader unions schemas by name.
    evolution = args.output / "new_schema.parquet"
    pq.write_table(pa.table({"id": ["new"], "product": ["P1"], "channel": ["web"]}), evolution)
    merged = connection.read_parquet([str(files[0]), str(evolution)], union_by_name=True, hive_partitioning=False)
    print("rows with channel", merged.filter("channel IS NOT NULL").aggregate("count(*)").fetchone()[0])


if __name__ == "__main__":
    main()
