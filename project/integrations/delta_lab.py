"""Read two immutable versions of a small local Delta table."""

import argparse
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="a new directory for this Delta table")
    args = parser.parse_args()
    if args.path.exists():
        parser.error("choose a new path so the demo can create versions 0 and 1")
    path = str(args.path.resolve())
    write_deltalake(path, pa.table({"product_id": ["P1"], "quantity": [2]}))
    write_deltalake(path, pa.table({"product_id": ["P2"], "quantity": [3]}), mode="append")
    before = DeltaTable(path, version=0).to_pyarrow_table().to_pylist()
    after = DeltaTable(path, version=1).to_pyarrow_table().to_pylist()
    print("version 0", before)
    print("version 1", sorted(after, key=lambda row: row["product_id"]))
    assert len(before) == 1 and len(after) == 2


if __name__ == "__main__":
    main()
