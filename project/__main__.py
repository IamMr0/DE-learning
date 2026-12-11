"""Run the labs from the repository root with python -m project."""

import argparse
import json
import logging
from datetime import date
from pathlib import Path

from project import batch, distributed, foundations, ingest, ml, operations, serving, stream, warehouse, workload
from project.events import profile_events
from project.io import DATES, FIXTURES, parse_utc


def iso_date(value):
    return date.fromisoformat(value).isoformat()


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def capstone(work):
    catalog = ingest.store_catalog(work)
    batch_runs = []
    for logical_date in DATES:
        batch.extract(work, logical_date)
        batch_runs.append(batch.publish(work, logical_date))
        batch.reconcile(work, logical_date)
    warehouse.build_warehouse(work)
    stream.replay_file(work, stop_after=4)
    streamed = stream.replay_file(work)
    return {
        "products": len(catalog), "batch": batch_runs, "sales": batch.sales(work),
        "stream": streamed, "report": str(serving.render_report(work)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=Path(".lab"), help="isolated directory for generated files")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in (
        "profile", "sql", "database", "sales", "warehouse", "map-reduce", "cache", "cdc",
        "contract", "report", "experiment", "train", "demo",
    ):
        commands.add_parser(name)

    catalog = commands.add_parser("catalog")
    catalog.add_argument("--http", action="store_true", help="use a real loopback HTTP server")

    for name in ("extract", "publish", "reconcile", "health", "metrics"):
        command = commands.add_parser(name)
        command.add_argument("date", type=iso_date)
        if name == "extract":
            command.add_argument("--source", type=Path, default=FIXTURES / "order_lines.csv")
        elif name == "publish":
            command.add_argument("--fail", action="store_true")
        elif name in {"health", "metrics"}:
            command.add_argument("--now", type=parse_utc)

    replay = commands.add_parser("stream")
    replay.add_argument("--source", type=Path, default=FIXTURES / "events.jsonl")
    replay.add_argument("--stop-after", type=int)
    replay.add_argument("--fail-offset", type=int)
    scenario = commands.add_parser("workload", help="run the flash-sale acceptance scenario")
    scenario.add_argument("--scale", type=positive_int, default=1, help="multiply the generated load (default 1)")
    sync = commands.add_parser("activate")
    sync.add_argument("--fail", action="store_true")
    suppress = commands.add_parser("suppress")
    suppress.add_argument("customer")
    suppress.add_argument("--request-id")
    access = commands.add_parser("access")
    access.add_argument("column")
    score = commands.add_parser("score")
    score.add_argument("model_id")
    score.add_argument("purchases", type=int)
    drift = commands.add_parser("drift")
    drift.add_argument("model_id")
    drift.add_argument("counts", type=int, nargs="+")
    args = parser.parse_args()
    work = args.work
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    actions = {
        "profile": lambda: profile_events(FIXTURES / "events.jsonl"),
        "sql": lambda: foundations.sql_report(work),
        "database": lambda: foundations.database_probe(work),
        "catalog": lambda: ingest.store_catalog(work, args.http),
        "extract": lambda: batch.extract(work, args.date, args.source),
        "publish": lambda: batch.publish(work, args.date, args.fail),
        "reconcile": lambda: batch.reconcile(work, args.date),
        "sales": lambda: batch.sales(work),
        "warehouse": lambda: warehouse.build_warehouse(work),
        "map-reduce": lambda: distributed.map_reduce(["P1"] * 8 + ["P2", "P3", "P4"]),
        "cache": distributed.cache_example,
        "cdc": lambda: distributed.apply_changes(
            {"P1": {"inventory": 9}}, 10,
            [{"offset": 10, "op": "delete", "id": "P1"},
             {"offset": 11, "op": "upsert", "id": "P2", "value": {"inventory": 4}},
             {"offset": 12, "op": "delete", "id": "P1"}],
        ),
        "stream": lambda: stream.replay_file(work, args.source, stop_after=args.stop_after, fail_offset=args.fail_offset),
        "health": lambda: operations.health(work, args.date, args.now or operations.utc_now()),
        "metrics": lambda: operations.prometheus_text(
            operations.health(work, args.date, args.now or operations.utc_now())
        ),
        "contract": operations.contract_report,
        "access": lambda: operations.restricted_view(work, args.column),
        "activate": lambda: serving.sync_segment(work, fail=args.fail),
        "suppress": lambda: serving.suppress_customer(work, args.customer, args.request_id),
        "experiment": lambda: operations.experiment_quality([("u1", "A"), ("u2", "B"), ("u1", "B"), ("u3", "A")]),
        "report": lambda: str(serving.render_report(work)),
        "train": lambda: ml.train(work),
        "score": lambda: ml.score(work, args.model_id, {"purchases_7d": args.purchases}),
        "drift": lambda: ml.detect_drift(work, args.model_id, args.counts),
        "demo": lambda: capstone(work),
        "workload": lambda: workload.run(work, args.scale),
    }
    result = actions[args.command]()
    if args.command == "metrics":
        print(result, end="")
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
