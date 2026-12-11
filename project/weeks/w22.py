"""Publish retail totals through a minimal read-only reporting boundary."""

from pathlib import Path
from sqlite3 import OperationalError

from project.operations import pseudonym, restricted_view
from project.io import database
from project.weeks._governance_capstone import load_sales
from project.workload import check


def run(work: Path) -> dict:
    load_sales(work)
    dates = restricted_view(work, "date")
    amounts = restricted_view(work)
    try:
        restricted_view(work, "customer_id")
    except PermissionError:
        column_decision = "Denied"
    else:
        raise RuntimeError("restricted column reached the reporting interface")
    try:
        with database(work / "retail.db", read_only=True) as reader:
            reader.execute("UPDATE order_lines SET unit_price_cents = 0")
    except OperationalError as error:
        if "readonly" not in str(error):
            raise
        write_decision = "Denied"
    else:
        raise RuntimeError("read-only connection accepted a write")
    check("sales after denied write", restricted_view(work), amounts)

    token = pseudonym("C1", b"synthetic-demo-key")
    check("stable join key", pseudonym("C1", b"synthetic-demo-key"), token)
    check("rotation changes join key", pseudonym("C1", b"synthetic-demo-rotation") != token, True)
    return {
        "title": "Least-privilege retail reporting",
        "summary": "An application allowlist and SQLite read-only connection protect this local reporting path.",
        "columns": ["Check", "Result"],
        "rows": [[day["date"] + " gross sales (cents)", amount["gross_sales_cents"]]
                 for day, amount in zip(dates, amounts, strict=True)] + [
            ["Customer ID request", column_decision],
            ["Write through reporting connection", write_decision],
            ["Fixture HMAC rotation", "Stable within one key, changed after rotation"],
        ],
    }
