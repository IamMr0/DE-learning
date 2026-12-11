"""Reconcile a two-date ETL publication, replay, and failed transaction."""

from pathlib import Path

from project import batch
from project.io import DATES, database


def run(work: Path) -> dict:
    reports = []
    for day in DATES:
        batch.extract(work, day)
        reports.append(batch.publish(work, day))

    before = batch.sales(work)
    batch.publish(work, DATES[0])
    if batch.sales(work) != before:
        raise RuntimeError("idempotent replay changed the mart")
    try:
        batch.publish(work, DATES[1], fail=True)
    except RuntimeError as error:
        if str(error) != "simulated failure before publish commit":
            raise
    else:
        raise RuntimeError("the injected commit failure did not occur")

    if batch.sales(work) != before or batch.reject_counts(work) != {DATES[1]: 1}:
        raise RuntimeError("the failed load changed the published mart or rejects")
    batch.publish(work, DATES[1])
    if batch.sales(work) != before:
        raise RuntimeError("retry published different sales")
    with database(work / "retail.db", read_only=True) as connection:
        failures = connection.execute("SELECT COUNT(*) FROM batch_runs WHERE status = 'failed'").fetchone()[0]
    if failures != 1:
        raise RuntimeError("expected one failed attempt in the run ledger")

    rows = []
    for day, report in zip(DATES, reports):
        counts = [report[key] for key in ("accepted", "duplicate", "rejected")]
        if report["raw"] != sum(counts):
            raise RuntimeError("ETL input accounting failed")
        sales = batch.reconcile(work, day)
        rows.append([day, report["raw"], *counts, sales["completed_orders"], sales["gross_sales_cents"]])
    return {
        "title": "Publish and reconcile two retail partitions",
        "summary": f"The run ledger recorded {failures} simulated pre-commit failure. Replay preserved both partitions.",
        "columns": ["UTC day", "Raw", "Accepted", "Duplicates", "Rejected", "Completed orders", "Sales (cents)"],
        "rows": rows,
    }
