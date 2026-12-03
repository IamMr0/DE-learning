"""Measure the batch loader with a controlled number of synthetic order lines."""

import argparse
from datetime import date
from pathlib import Path
from time import perf_counter

from project import batch
from project.io import atomic_write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rows", type=int)
    args = parser.parse_args()
    if args.rows < 1:
        parser.error("rows must be positive")
    work = Path(".lab/load") / str(args.rows)
    day = date(2025, 1, 4).isoformat()
    path = work / "input.csv"
    header = "order_id,line_number,customer_id,product_id,ordered_at,status,quantity,unit_price\n"
    lines = "".join(f"L{index},1,C1,P1,{day}T00:00:00Z,completed,2,12.50\n" for index in range(args.rows))
    atomic_write(path, header + lines)
    started = perf_counter()
    batch.extract(work, day, path)
    output = batch.publish(work, day)
    elapsed = perf_counter() - started
    assert output["accepted"] == args.rows
    assert batch.reconcile(work, day)["gross_sales_cents"] == 2500 * args.rows
    print(f"{args.rows} rows in {elapsed:.3f}s, {args.rows / elapsed:.0f} rows/s")


if __name__ == "__main__":
    main()
