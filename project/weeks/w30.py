"""Resume a durable click replay and expose event-time windows."""

from pathlib import Path
from tempfile import mkdtemp

from project import stream
from project.workload import check


def run(work: Path) -> dict:
    work = Path(mkdtemp(prefix="replay-", dir=work))
    first = stream.replay_file(work, stop_after=4)
    resumed = stream.replay_file(work)
    replayed = stream.replay_file(work)
    check("initial offsets persisted", sum(first["counts"].values()), 4)
    check("resumed offsets replayed", resumed["attempt"]["replayed"], 4)
    check("fully processed offsets replayed", replayed["attempt"], {"replayed": 8})
    check("replay leaves durable decisions unchanged", replayed["counts"], resumed["counts"])
    check("replay leaves windows unchanged", replayed["windows"], resumed["windows"])
    check("accepted events equal window views", sum(row["views"] for row in resumed["windows"]),
          resumed["counts"]["accepted"])
    return {
        "title": "Durable click replay and event-time windows",
        "summary": "A file simulates an ordered stream. The resume skips four committed offsets, and the window sink reconciles with accepted input.",
        "columns": ["UTC window start or check", "Product or decision", "Count", "State"],
        "rows": [
            *[[row["window_start"], row["product_id"], row["views"], "Finalized" if row["finalized"] else "Open"]
              for row in resumed["windows"]],
            *[["Input decisions", key, value, "Committed"] for key, value in sorted(resumed["counts"].items())],
            ["Complete replay", "Offsets skipped", replayed["attempt"]["replayed"], "Matched prior state"],
        ],
    }
