"""Generate and verify a local flash-sale workload through the retail pipeline."""

import csv
import logging
from io import StringIO
from pathlib import Path
from tempfile import mkdtemp
from time import perf_counter

from project import batch, operations, stream
from project.io import atomic_write, database, json_lines, json_text, query

DAY = "2025-01-04"


def order_files(work, orders, corrections):
    baseline = work / "orders-initial.csv"
    corrected = work / "orders-corrected.csv"
    buffer = StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(("order_id", "line_number", "customer_id", "product_id", "ordered_at",
                     "status", "quantity", "unit_price"))
    writer.writerows(
        (f"B{i}", 1, "C1", "P1", f"{DAY}T10:01:00Z", "completed", 2, "12.50")
        for i in range(orders)
    )
    atomic_write(baseline, buffer.getvalue())

    late_order = ("L0", 1, "C2", "P2", f"{DAY}T10:11:00Z", "completed", 1, "7.50")
    writer.writerows((f"L{i}", *late_order[1:]) for i in range(corrections))
    writer.writerow(late_order)
    writer.writerow(("bad", *late_order[1:6], 0, "7.50"))
    atomic_write(corrected, buffer.getvalue())
    return baseline, corrected


def click_file(work, steady, burst):
    def view(event_id, event_time, product):
        return {
            "event_id": event_id, "event_time": f"{DAY}T{event_time}Z",
            "ingested_at": f"{DAY}T10:17:00Z", "event_type": "view",
            "product_id": product, "customer_id": "C1",
        }

    def events():
        first = view("S0", "10:01:00", "P2")
        yield first
        for i in range(1, steady):
            yield view(f"S{i}", "10:01:00", "P2")
        for i in range(burst):
            yield view(f"B{i}", "10:11:00", "P1")
        yield view("on-cutoff", "10:06:00", "P2")
        yield view("past-cutoff", "10:05:59", "P1")
        yield first
        yield view("invalid", "10:11:00", "")
        yield view("advance", "10:16:00", "P1")

    path = work / "clicks.jsonl"
    atomic_write(path, json_lines(events()))
    return path


def check(label, actual, expected):
    if actual != expected:
        raise RuntimeError(f"{label}: expected {expected!r}, got {actual!r}")


def expect_failure(message, operation, *args, **kwargs):
    try:
        operation(*args, **kwargs)
    except RuntimeError as error:
        if str(error) == message:
            return str(error)
        raise
    raise RuntimeError(f"fault injection did not raise: {message}")


def run_batch(work, orders, corrections):
    baseline, corrected = order_files(work, orders, corrections)
    baseline_sales = {"date": DAY, "completed_orders": orders, "gross_sales_cents": 2500 * orders}
    corrected_sales = {
        "date": DAY, "completed_orders": orders + corrections,
        "gross_sales_cents": 2500 * orders + 750 * corrections,
    }
    started = perf_counter()
    initial_manifest = batch.extract(work, DAY, baseline)
    initial = batch.publish(work, DAY)
    initial_seconds = perf_counter() - started
    check("initial sales", batch.reconcile(work, DAY), baseline_sales)
    check("initial publish counts", {key: initial[key] for key in ("raw", "accepted", "duplicate", "rejected")},
          {"raw": orders, "accepted": orders, "duplicate": 0, "rejected": 0})

    manifest = batch.extract(work, DAY, corrected)
    failure = expect_failure("simulated failure before publish commit", batch.publish, work, DAY, fail=True)
    after_failure = batch.sales(work)
    check("sales after publish rollback", after_failure, [baseline_sales])
    check("rejects after publish rollback", batch.reject_counts(work), {})
    failure_health = operations.health(work, DAY, operations.utc_now())
    check("audit after publish rollback", failure_health["outcomes"], [
        {"status": "failed", "runs": 1, "rejected": 0},
        {"status": "success", "runs": 1, "rejected": 0},
    ])

    started = perf_counter()
    recovered = batch.publish(work, DAY)
    retry_seconds = perf_counter() - started
    expected_counts = {"raw": orders + corrections + 2, "accepted": orders + corrections,
                       "duplicate": 1, "rejected": 1}
    check("recovered publish counts", {key: recovered[key] for key in expected_counts}, expected_counts)
    check("recovered reject count", batch.reject_counts(work), {DAY: 1})
    reconciled = batch.reconcile(work, DAY)
    check("reconciled sales after retry", reconciled, corrected_sales)
    return {
        "initial_manifest": initial_manifest, "initial_publish": initial,
        "initial_sales": baseline_sales, "initial_extract_publish_seconds": round(initial_seconds, 3),
        "correction_manifest": manifest, "failure": failure, "sales_after_failure": after_failure,
        "audit_after_failure": failure_health["outcomes"], "retry_publish": recovered,
        "reconciled_sales": reconciled, "retry_publish_seconds": round(retry_seconds, 3),
    }


def run_stream(work, steady, burst):
    source = click_file(work, steady, burst)
    half_burst = burst // 2
    fail_offset = steady + half_burst
    input_rows = steady + burst + 5
    old_window = f"{DAY}T10:00:00+00:00"
    new_window = f"{DAY}T10:10:00+00:00"
    started = perf_counter()
    failure = expect_failure(
        "simulated stream failure before sink commit", stream.replay_file, work, source, fail_offset=fail_offset,
    )
    first_seconds = perf_counter() - started
    checkpoint = stream.replay_file(work, source, stop_after=0)
    check("state after stream rollback", checkpoint, {
        "attempt": {}, "counts": {"accepted": fail_offset},
        "windows": [
            {"window_start": old_window, "product_id": "P2", "views": steady, "finalized": False},
            {"window_start": new_window, "product_id": "P1", "views": half_burst, "finalized": False},
        ],
    })
    started = perf_counter()
    resumed = stream.replay_file(work, source)
    resume_seconds = perf_counter() - started
    counts = {"accepted": steady + burst + 2, "duplicate": 1, "invalid": 1, "late": 1}
    windows = [
        {"window_start": old_window, "product_id": "P2", "views": steady + 1, "finalized": True},
        {"window_start": new_window, "product_id": "P1", "views": burst + 1, "finalized": False},
    ]
    check("resumed stream", resumed, {
        "attempt": {**counts, "accepted": half_burst + 2, "replayed": fail_offset},
        "counts": counts, "windows": windows,
    })
    # The fresh database contains one file stream. Audit each injected tail record by offset.
    with database(work / "retail.db", read_only=True) as connection:
        tail = query(connection, """
            SELECT source_offset, event_id, decision FROM stream_input
            WHERE source_partition=0 AND source_offset>=? ORDER BY source_offset
        """, (steady + burst,))
    check("stream tail decisions", [(row["event_id"], row["decision"]) for row in tail], [
        ("on-cutoff", "accepted"), ("past-cutoff", "late"), ("S0", "duplicate"),
        (None, "invalid"), ("advance", "accepted"),
    ])
    started = perf_counter()
    replayed = stream.replay_file(work, source)
    replay_seconds = perf_counter() - started
    check("fully replayed stream", replayed, {
        "attempt": {"replayed": input_rows}, "counts": counts, "windows": windows,
    })
    return {
        "input_rows": input_rows, "source_bytes": source.stat().st_size, "failure": failure,
        "failed_offset": fail_offset, "checkpoint": checkpoint, "resumed": resumed,
        "tail_decisions": tail, "replayed": replayed,
        "first_attempt_seconds": round(first_seconds, 3), "resume_seconds": round(resume_seconds, 3),
        "replay_seconds": round(replay_seconds, 3),
        "resume_offsets_per_second": round(input_rows / resume_seconds),
    }


def run(work, scale):
    work.mkdir(parents=True, exist_ok=True)
    work = Path(mkdtemp(prefix="flash-sale-", dir=work))
    logging.info("flash-sale workload directory %s", work)
    started = perf_counter()
    batch_result = run_batch(work, 1000 * scale, 100 * scale)
    stream_result = run_stream(work, 1000 * scale, 4000 * scale)
    evidence = work / "acceptance.json"
    result = {
        "status": "passed", "scale": scale, "work": str(work), "evidence": str(evidence),
        "batch": batch_result, "stream": stream_result, "total_seconds": round(perf_counter() - started, 3),
    }
    atomic_write(evidence, json_text(result) + "\n")
    return result
