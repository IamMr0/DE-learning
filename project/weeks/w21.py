"""Reproduce a partition freshness incident and verify targeted recovery."""

from datetime import timedelta
from pathlib import Path

from project import batch, operations
from project.io import DATES, atomic_write, database, parse_utc


def run(work: Path) -> dict:
    day = DATES[1]
    batch.extract(work, DATES[0])
    batch.publish(work, DATES[0])
    missing = operations.health(work, day, operations.utc_now())
    batch.extract(work, day)
    batch.publish(work, day)
    approved = batch.sales(work)
    initial = operations.health(work, day, operations.utc_now())
    incident_clock = parse_utc(initial["last_success"]) + timedelta(seconds=601)
    try:
        batch.publish(work, day, fail=True)
    except RuntimeError as error:
        if str(error) != "simulated failure before publish commit":
            raise
    else:
        raise RuntimeError("expected publish failure")
    failed = operations.health(work, day, incident_clock)
    with database(work / "retail.db", read_only=True) as conn:
        failure = conn.execute(
            "SELECT run_id, date FROM batch_runs WHERE status='failed' AND date=?", (day,)
        ).fetchone()
    atomic_write(work / "incident.prom", operations.prometheus_text(failed))
    if not missing["stale"] or initial["stale"] or not failed["stale"] or batch.sales(work) != approved:
        raise RuntimeError("freshness or failed publication check did not match")
    batch.publish(work, day)
    reconciled = batch.reconcile(work, day)
    after = operations.health(work, day, operations.utc_now())
    failures = {outcome["status"]: outcome["runs"] for outcome in after["outcomes"]}
    if not failure or after["stale"] or failures.get("failed") != 1 or reconciled["gross_sales_cents"] != 3250:
        raise RuntimeError("partition recovery did not meet the objective")
    atomic_write(work / "recovered.prom", operations.prometheus_text(after))
    return {
        "title": "Retail freshness incident",
        "summary": "A 600-second freshness objective detects a missing partition and a simulated stale publish. A targeted rerun reconciles 3,250 cents.",
        "columns": ["Step", "Partition", "Age (s)", "Objective", "Evidence"],
        "rows": [
            ["Before first publish", day, "no success", "breached", "Missing partition"],
            ["Before incident", day, initial["age_seconds"], "healthy", "Verified baseline"],
            ["After failed publish", day, failed["age_seconds"], "breached", failure["run_id"]],
            ["After targeted rerun", day, after["age_seconds"], "healthy", "3,250 cents reconciled"],
        ],
    }
