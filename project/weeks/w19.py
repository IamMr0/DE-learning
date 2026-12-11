"""Run a data quality gate, test a corrupt candidate, and check experiment input."""

from pathlib import Path
from time import perf_counter

from project import batch, operations
from project.io import DATES, atomic_write, database


def load(work, size):
    day = "2025-01-04"
    source = work / "orders.csv"
    header = "order_id,line_number,customer_id,product_id,ordered_at,status,quantity,unit_price\n"
    lines = "".join(
        f"L{index},1,C1,P1,{day}T00:00:00Z,completed,2,12.50\n" for index in range(size)
    )
    atomic_write(source, header + lines)
    started = perf_counter()
    batch.extract(work, day, source)
    result = batch.publish(work, day)
    elapsed = perf_counter() - started
    gross = batch.reconcile(work, day)["gross_sales_cents"]
    if result["accepted"] != size or gross != size * 2500:
        raise RuntimeError("load probe did not reconcile to the fixture formula")
    return [f"Load probe ({size} rows)", "Approved", gross, f"{size / elapsed:,.0f} rows/s"]


def run(work: Path) -> dict:
    day = DATES[0]
    release = batch.extract(work, day)
    batch.publish(work, day)
    previous = batch.sales(work)
    payload = work / "raw" / day / f"{release['sha256']}.jsonl"
    clean = payload.read_text(encoding="utf-8")
    atomic_write(payload, clean + "{}\n")
    try:
        batch.publish(work, day)
    except ValueError as error:
        if str(error) != "raw partition checksum mismatch":
            raise
    else:
        raise RuntimeError("checksum gate accepted modified raw data")
    with database(work / "retail.db", read_only=True) as conn:
        latest_failure = conn.execute(
            "SELECT COUNT(*) FROM batch_runs WHERE date=? AND status='failed'", (day,)
        ).fetchone()[0]
    if batch.sales(work) != previous or latest_failure != 1:
        raise RuntimeError("failed candidate changed the approved publication")
    batch.extract(work, day)
    passed = batch.publish(work, day)
    verified = batch.reconcile(work, day)
    if previous != batch.sales(work) or verified["gross_sales_cents"] != 3000:
        raise RuntimeError("corrected candidate did not match the approved publication")

    quality = operations.experiment_quality([("u1", "A"), ("u2", "B"), ("u1", "B"), ("u3", "A")])
    if quality != {"unique_by_variant": {"A": 2, "B": 1}, "duplicates": 1, "conflicts": 1}:
        raise RuntimeError("experiment integrity regression")
    rows = [
        ["Corrupt candidate", "Blocked", previous[0]["gross_sales_cents"], "checksum mismatch"],
        ["Corrected candidate", "Approved", verified["gross_sales_cents"],
         f"{passed['accepted']} accepted lines"],
        ["Experiment assignment", "Blocked", "—",
         f"{quality['duplicates']} duplicate exposure, {quality['conflicts']} variant conflict"],
        load(work / "load-100", 100),
        load(work / "load-1000", 1000),
    ]
    return {
        "title": "Release gates for data and experiment inputs",
        "summary": "Local promotion simulation with real pipeline checks. A corrupted candidate leaves the approved publication readable and the repaired candidate reconciles.",
        "columns": ["Candidate", "Gate", "Visible gross (cents)", "Evidence"],
        "rows": rows,
    }
