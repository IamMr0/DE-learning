"""Exercise stream cutoffs, a rolled-back checkpoint, and contiguous CDC."""

from pathlib import Path

from project import stream
from project.distributed import apply_changes
from project.io import atomic_write, database, json_lines, json_text


def run(work: Path) -> dict:
    events = [
        ("open", "10:01:00"), ("advance", "10:16:00"), ("within", "10:12:00"),
        ("cutoff", "10:11:00"), ("late", "10:10:59"), ("open", "10:01:00"),
        ("close", "10:26:00"),
    ]
    source = work / "cutoffs.jsonl"
    atomic_write(source, json_lines({
        "event_id": event, "event_time": f"2025-01-01T{time}Z",
        "ingested_at": "2025-01-01T10:27:00Z", "event_type": "view",
        "customer_id": "C1", "product_id": "P1",
    } for event, time in events))
    try:
        stream.replay_file(work, source, fail_offset=3)
    except RuntimeError as error:
        if str(error) != "simulated stream failure before sink commit":
            raise
    else:
        raise RuntimeError("stream failure was not triggered")
    resumed = stream.replay_file(work, source)
    restarted = stream.replay_file(work, source)
    with database(work / "retail.db", read_only=True) as conn:
        decisions = [row["decision"] for row in conn.execute(
            "SELECT decision FROM stream_input ORDER BY source_offset"
        )]
    expected = ["accepted", "accepted", "accepted", "accepted", "late", "duplicate", "accepted"]
    if (decisions != expected or resumed["attempt"].get("replayed") != 3
            or restarted["attempt"] != {"replayed": 7} or restarted["windows"] != resumed["windows"]):
        raise RuntimeError("watermark or restart check failed")

    snapshot = {"P1": {"inventory": 9}, "P9": {"inventory": 1}}
    offset = 20
    changes = [
        {"offset": 21, "op": "upsert", "id": "P1", "value": {"inventory": 8}},
        {"offset": 22, "op": "upsert", "id": "P2", "value": {"inventory": 4}},
        {"offset": 23, "op": "delete", "id": "P9"},
    ]
    try:
        apply_changes(snapshot, offset, changes[1:])
    except ValueError as error:
        if not str(error).startswith("unexpected log offset"):
            raise
    else:
        raise RuntimeError("CDC applied a log with missing offsets")
    state, checkpoint = apply_changes(snapshot, offset, changes)
    if state != {"P1": {"inventory": 8}, "P2": {"inventory": 4}} or checkpoint != 23:
        raise RuntimeError("CDC snapshot and log did not reconcile")
    atomic_write(work / "inventory.json", json_text({"offset": checkpoint, "state": state}))

    rows = [
        ["Window start (UTC)", row["window_start"][11:19], row["views"],
         "finalized" if row["finalized"] else "open"]
        for row in resumed["windows"]
    ]
    rows.extend([
        ["Event at exact cutoff", "10:11:00", 1, decisions[3]],
        ["Event one second older than cutoff", "10:10:59", decisions.count("late"), decisions[4]],
        ["Previously accepted event", "10:01:00", decisions.count("duplicate"), decisions[5]],
        ["Full restart", "Offsets", restarted["attempt"]["replayed"], "replayed"],
        ["CDC checkpoint", checkpoint, len(state), "gap repaired"],
    ])
    return {
        "title": "Event-time cutoff and CDC recovery",
        "summary": "SQLite stream windows reconcile to a batch reference after restart. A simulated CDC log rejects a gap and resumes from a consistent snapshot.",
        "columns": ["Probe", "Time or offset", "Records", "Status"],
        "rows": rows,
    }
