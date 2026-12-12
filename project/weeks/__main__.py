"""Run a weekly pipeline and publish its dashboard snapshot."""

import argparse
import json
import math
import os
from importlib import import_module
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory


def encode_report(week, report):
    title, summary, columns, rows = (report[k] for k in ("title", "summary", "columns", "rows"))
    if not all(isinstance(s, str) and s.strip() for s in (title, summary)):
        raise ValueError("A report needs a title and summary")
    if not isinstance(columns, list) or not columns or not all(isinstance(c, str) and c.strip() for c in columns):
        raise ValueError("Expected named columns")
    if not isinstance(rows, list):
        raise ValueError("Expected a list of rows")
    for row in rows:
        if not isinstance(row, list) or len(row) != len(columns):
            raise ValueError("Row width must match the columns")
        for cell in row:
            if type(cell) not in (str, int, float) or (type(cell) is float and not math.isfinite(cell)):
                raise ValueError("Expected a text or finite numeric cell")
    payload = json.dumps(dict(week=week, title=title, summary=summary, columns=columns, rows=rows),
                         ensure_ascii=False, allow_nan=False).encode("utf-8")
    if len(payload) > 256 * 1024:
        raise ValueError("Studio snapshots must fit within 256 KiB")
    return payload


def publish(week, output):
    if week not in range(1, 33):
        raise ValueError("Choose week 1 through 32")
    module = import_module(f"project.weeks.w{week:02d}")
    with TemporaryDirectory(prefix=f"de-week-{week:02d}-") as work:
        payload = encode_report(week, module.run(Path(work)))
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"week-{week:02d}.json"
    with NamedTemporaryFile(dir=output, delete=False) as stage:
        staged_path = Path(stage.name)
    try:
        staged_path.write_bytes(payload)
        # Allow the read-only service account to read the published synthetic aggregate.
        staged_path.chmod(0o644)
        os.replace(staged_path, target)
    finally:
        staged_path.unlink(missing_ok=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--lab", "--week", dest="week", type=int, choices=range(1, 33),
                           metavar="1-32", help="publish a catalog lab by ID from the study plan")
    selection.add_argument("--all", action="store_true", help="publish all 32 worked projects")
    parser.add_argument("--output", type=Path, default=Path(".lab/studio"))
    args = parser.parse_args()
    for week in range(1, 33) if args.all else [args.week]:
        print(publish(week, args.output), flush=True)


if __name__ == "__main__":
    main()
