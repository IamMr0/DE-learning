"""Run logical dates through a small scheduler simulation over real batch tasks."""

from pathlib import Path

from project import batch, ingest
from project.io import DATES


def run(work: Path) -> dict:
    ingest.store_catalog(work)
    rows = []

    def attempt(day, step_fault=None):
        try:
            source = work / "unavailable.csv" if step_fault == "extract" else None
            manifest = batch.extract(work, day, source) if source else batch.extract(work, day)
        except FileNotFoundError:
            if step_fault != "extract":
                raise
            return [day, "failed", "blocked", "blocked", "—"]
        try:
            batch.publish(work, manifest["date"], fail=step_fault == "publish")
        except RuntimeError as error:
            if step_fault != "publish" or str(error) != "simulated failure before publish commit":
                raise
            return [day, "complete", "failed", "blocked", "—"]
        sales = batch.reconcile(work, manifest["date"])
        return [day, "complete", "complete", "complete", sales["gross_sales_cents"]]

    rows.append(attempt(DATES[0]))
    baseline = batch.sales(work)
    rows.append(attempt(DATES[1], "extract"))
    rows.append(attempt(DATES[1], "publish"))
    if batch.sales(work) != baseline or [row[1:4] for row in rows[1:]] != [
        ["failed", "blocked", "blocked"], ["complete", "failed", "blocked"],
    ]:
        raise RuntimeError("failed tasks did not stop downstream publication")
    rows.append(attempt(DATES[1]))
    before_retry = batch.sales(work)
    rows.append(attempt(DATES[1]))
    if batch.sales(work) != before_retry or rows[3] != rows[4]:
        raise RuntimeError("retry changed the published partition")
    return {
        "title": "Intervals, upstream faults and retry",
        "summary": "Local scheduler simulation with real retail ETL. Two upstream faults block downstream work, then the targeted retry reconciles.",
        "columns": ["Logical date", "Extract", "Publish", "Reconcile", "Gross (cents)"],
        "rows": rows,
    }
