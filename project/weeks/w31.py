"""Recover a failed batch and stream transaction and verify reporting access."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import mkdtemp

from project import batch, operations, stream
from project.io import DATES, database
from project.weeks._governance_capstone import corrected_order_file, load_sales
from project.workload import check, expect_failure


def run(work: Path) -> dict:
    work = Path(mkdtemp(prefix="incident-", dir=work))
    day = DATES[-1]
    load_sales(work, DATES[-1:])
    before = batch.sales(work)[0]
    batch.extract(work, day, source=corrected_order_file(work))
    expect_failure("simulated failure before publish commit", batch.publish, work, day, fail=True)
    after_failure = batch.sales(work)[0]
    check("rolled back sales", after_failure, before)
    future = datetime.now(timezone.utc) + timedelta(days=1)
    stale = operations.health(work, day, future)
    check("simulated stale batch data", stale["stale"], True)
    failed_runs = next(row["runs"] for row in stale["outcomes"] if row["status"] == "failed")
    check("failed audit runs", failed_runs, 1)

    batch.publish(work, day)
    repaired = batch.reconcile(work, day)
    check("recovery published corrected sales", repaired["gross_sales_cents"], 4000)
    healthy = operations.health(work, day, operations.utc_now())
    check("fresh after recovery", healthy["stale"], False)
    try:
        operations.restricted_view(work, "customer_id")
    except PermissionError:
        access = "Denied"
    else:
        raise RuntimeError("unexpected raw customer access")

    expect_failure("simulated stream failure before sink commit", stream.replay_file, work, fail_offset=2)
    with database(work / "retail.db", read_only=True) as db:
        offsets = [row[0] for row in db.execute("SELECT source_offset FROM stream_input ORDER BY source_offset")]
    check("durable offsets after crash", offsets, [0, 1])
    replay = stream.replay_file(work)
    check("retry skips committed offsets", replay["attempt"]["replayed"], 2)
    check("accepted after retry", replay["counts"]["accepted"], 5)
    return {
        "title": "Incident rollback, recovery, and access checks",
        "summary": "Simulated failures leave the last sales publication and committed stream offsets intact. Recovery publishes the corrected partition and resumes the stream.",
        "columns": ["Check", "Result"],
        "rows": [
            ["Batch failed audit runs", failed_runs],
            ["Gross cents after rollback", after_failure["gross_sales_cents"]],
            ["Freshness using simulated future clock", "Stale" if stale["stale"] else "Fresh"],
            ["Gross cents after recovery", repaired["gross_sales_cents"]],
            ["Freshness after recovery", "Stale" if healthy["stale"] else "Fresh"],
            ["Committed offsets before retry", len(offsets)],
            ["Accepted events after retry", replay["counts"]["accepted"]],
            ["Customer column request", access],
        ],
    }
