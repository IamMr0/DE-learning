"""Build and reconcile a backfill, then publish a late price correction."""

from pathlib import Path

from project import batch, foundations, warehouse
from project.io import DATES
from project.weeks._governance_capstone import corrected_order_file, load_sales
from project.workload import check


def run(work: Path) -> dict:
    first_runs = load_sales(work)
    baseline = batch.sales(work)
    check("baseline agrees with independent normalized SQL", baseline, foundations.sql_report(work)["daily_sales"])

    day = DATES[-1]
    batch.extract(work, day, source=corrected_order_file(work))
    corrected = batch.publish(work, day)
    rerun = batch.publish(work, day)
    check("correction is repeatable", [rerun[key] for key in ("raw", "accepted", "duplicate", "rejected")],
          [corrected[key] for key in ("raw", "accepted", "duplicate", "rejected")])
    check("unaffected partition", batch.reconcile(work, DATES[0]), baseline[0])
    final = batch.reconcile(work, day)
    check("corrected day", final, {"date": day, "completed_orders": 3, "gross_sales_cents": 4000})
    city_sales = warehouse.build_warehouse(work)
    check("warehouse agrees for corrected day",
          sum(row["gross_sales_cents"] for row in city_sales if row["date"] == day), final["gross_sales_cents"])

    rows = []
    for stage, load, amounts in [
        ("Backfill", first_runs[0], baseline[0]), ("Backfill", first_runs[1], baseline[1]),
        ("Corrected rerun", rerun, final),
    ]:
        rows.append([stage, amounts["date"], load["accepted"], load["duplicate"], load["rejected"],
                     amounts["completed_orders"], amounts["gross_sales_cents"]])
    return {
        "title": "Backfill, reconcile, and publish a correction",
        "summary": "A simulated late price correction replaces one UTC partition, reconciles against raw input, and leaves the earlier partition intact.",
        "columns": ["Stage", "UTC date", "Accepted", "Duplicates", "Rejected", "Completed orders", "Gross cents"],
        "rows": rows,
    }
