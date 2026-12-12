"""Run the Study Week 8 on-call drill against a disposable local stack."""

import csv
import json
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from time import monotonic, sleep
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen
from uuid import uuid4

from project import batch, operations
from project.io import DATES, FIXTURES, csv_rows, database, query
from project.workload import check

SIBLING, AFFECTED = DATES
OBJECTIVE_SECONDS = 600
STALE_ALERT = "RetailBatchStale"
EXPORTER_ALERT = "RetailExporterUnavailable"
AGE_METRIC = "retail_batch_age_seconds"
RUNS_METRIC = "retail_batch_runs_total"
COMPOSE_FILE = Path(__file__).with_name("oncall.compose.yml").resolve()


def record(evidence, name, value):
    (evidence / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def command(evidence, name, argv, *, env=None, exit_code=0):
    result = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", env=env)
    (evidence / f"{name}.log").write_text(result.stdout + result.stderr, encoding="utf-8")
    check(f"{name} exit status (see {evidence / (name + '.log')})", result.returncode, exit_code)
    return result


def previous_fixture(work):
    rows = csv_rows(FIXTURES / "order_lines.csv")
    old_line, = [row for row in rows if (row["order_id"], row["line_number"]) == ("O4", "2")]
    check("fixture price before creating the older version", old_line["unit_price"], "5.00")
    old_line["unit_price"] = "4.00"
    source = work / "previous.csv"
    with source.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    return source


def partition_state(work, day):
    with database(work / "retail.db", read_only=True) as conn:
        rows = query(conn, "SELECT * FROM order_lines WHERE date=? ORDER BY order_id, line_number", (day,))
        audit = query(conn, "SELECT * FROM batch_runs WHERE date=? ORDER BY rowid", (day,))
    return rows, audit


def prometheus(endpoint, path):
    with urlopen(endpoint + "/api/v1/" + path, timeout=3) as response:
        payload = json.load(response)
    check("Prometheus API status", payload["status"], "success")
    return payload["data"]


def wait_for_monitor(endpoint, alert_state, failed_runs):
    selector = f'{{__name__=~"up|{AGE_METRIC}|{RUNS_METRIC}",job="retail"}}'
    deadline = monotonic() + 110
    observed = None
    while monotonic() < deadline:
        try:
            samples = prometheus(endpoint, "query?" + urlencode({"query": selector}))["result"]
            rules = prometheus(endpoint, "rules")["groups"]
        except (URLError, TimeoutError):
            sleep(1)
            continue
        values = {(row["metric"]["__name__"], row["metric"].get("status")): row["value"][1]
                  for row in samples}
        alerts = {rule["name"]: rule["state"] for group in rules for rule in group["rules"]}
        age = values.get((AGE_METRIC, None))
        observed = {
            "observed_at_utc": operations.utc_now().isoformat(),
            "up": int(values.get(("up", None), 0)),
            "age_seconds": float(age) if age is not None else None,
            "failed_runs": int(values.get((RUNS_METRIC, "failed"), -1)),
            "success_runs": int(values.get((RUNS_METRIC, "success"), -1)),
            "alerts": alerts,
        }
        if (observed["up"] == 1 and observed["failed_runs"] == failed_runs
                and age is not None and (float(age) > OBJECTIVE_SECONDS) == (alert_state != "inactive")
                and alerts.get(STALE_ALERT) == alert_state and alerts.get(EXPORTER_ALERT) == "inactive"):
            return observed
        sleep(1)
    raise RuntimeError(f"Prometheus did not reach {alert_state}; last observation was {observed}")


def run_incident(work, evidence):
    def pipeline(name, *args, exit_code=0):
        return command(evidence, name, [sys.executable, "-m", "project", "--work", str(work), *args],
                       exit_code=exit_code)

    def compose(name, *args):
        return command(evidence, name, docker + list(args), env=env)

    pipeline("sibling-extract", "extract", SIBLING)
    pipeline("sibling-publish", "publish", SIBLING)
    pipeline("baseline-extract", "extract", AFFECTED, "--source", str(previous_fixture(work)))
    pipeline("baseline-publish", "publish", AFFECTED)
    (work / "retail.db").chmod(0o644)
    sibling_state = partition_state(work, SIBLING)
    sibling_run_ids = [run["run_id"] for run in sibling_state[1]]
    prior = batch.sales(work)
    check("baseline partition totals", [row["gross_sales_cents"] for row in prior], [3000, 3150])

    compose_project = f"de-oncall-{uuid4().hex[:12]}"
    docker = ["docker", "compose", "-f", str(COMPOSE_FILE), "-p", compose_project]
    env = dict(os.environ, DRILL_WORK=work.as_posix())
    record(evidence, "stack", {"compose_project": compose_project})
    try:
        compose("stack-start", "up", "--build", "-d", "--wait", "--wait-timeout", "75")
        address = compose("prometheus-port", "port", "prometheus", "9090").stdout.strip()
        endpoint = f"http://{address}"
        print(f"Watching Prometheus at {endpoint}", flush=True)
        monitor = wait_for_monitor(endpoint, "inactive", failed_runs=0)
        check("Prometheus baseline success count", monitor["success_runs"], 1)
        record(evidence, "01-good", {"monitor": monitor, "sales": prior, "sibling_run_ids": sibling_run_ids})
        print(f"Healthy publication for {AFFECTED}. Staging a correction and injecting a failed publish.",
              flush=True)

        pipeline("candidate-extract", "extract", AFFECTED)
        now = operations.utc_now()
        old_success = (now - timedelta(seconds=OBJECTIVE_SECONDS + 1)).isoformat()
        with database(work / "retail.db") as conn:
            conn.execute("UPDATE batch_runs SET finished_at=? WHERE date=? AND status='success'",
                         (old_success, AFFECTED))
        prior_rows, prior_audit = partition_state(work, AFFECTED)
        result = pipeline("failed-publish", "publish", AFFECTED, "--fail", exit_code=1)
        error_log = json.loads(result.stderr.splitlines()[0])
        check("simulated failure raised", "simulated failure before publish commit" in result.stderr, True)
        after_rows, after_audit = partition_state(work, AFFECTED)
        failed = after_audit[-1]
        check("failure matches CLI log", error_log, {"run_id": failed["run_id"], "date": AFFECTED,
                                                     "status": "failed"})
        check("failed run recorded", failed["status"], "failed")
        check("prior success audit preserved", after_audit, prior_audit + [failed])
        check("prior published facts preserved", after_rows, prior_rows)
        check("published totals after failure", batch.sales(work), prior)
        check("sibling after failure", partition_state(work, SIBLING), sibling_state)
        health = operations.health(work, AFFECTED, operations.utc_now())
        check("local partition marked stale", health["stale"], True)
        record(evidence, "02-stale", {"health": health, "failed_run": failed, "sales": prior,
                                      "preserved_success_run_id": prior_audit[-1]["run_id"]})
        pending = wait_for_monitor(endpoint, "pending", failed_runs=1)
        record(evidence, "03-pending", pending)
        firing = wait_for_monitor(endpoint, "firing", failed_runs=1)
        record(evidence, "04-firing", firing)
        print(f"{STALE_ALERT} firing. Failed run {failed['run_id']}. Rerunning {AFFECTED} only.", flush=True)

        rerun = pipeline("targeted-rerun", "publish", AFFECTED)
        reconciled = pipeline("affected-reconciliation", "reconcile", AFFECTED)
        sibling = pipeline("sibling-reconciliation", "reconcile", SIBLING)
        recovered = wait_for_monitor(endpoint, "inactive", failed_runs=1)
        check("Prometheus recovery success count", recovered["success_runs"], 2)
        target_result, sibling_result = json.loads(reconciled.stdout), json.loads(sibling.stdout)
        check("reconciled target", target_result,
              {"date": AFFECTED, "completed_orders": 2, "gross_sales_cents": 3250})
        check("reconciled sibling", sibling_result, prior[0])
        after_sibling_state = partition_state(work, SIBLING)
        check("sibling facts and audit after rerun", after_sibling_state, sibling_state)
        record(evidence, "05-recovered", {"monitor": recovered, "run": json.loads(rerun.stdout),
                                          "affected": target_result, "sibling": sibling_result,
                                          "sibling_run_ids": [run["run_id"] for run in after_sibling_state[1]]})
        print(f"{STALE_ALERT} inactive. Both dates reconcile. Checking access and restore suppression.", flush=True)

        for name in ("init", "access"):
            compose(f"postgres-{name}", "exec", "-T", "postgres", "psql", "-U", "retail", "-d", "retail",
                    "-v", "ON_ERROR_STOP=1", "-f", f"/lessons/{name}.sql")
        command(evidence, "restore-suppression", [sys.executable, "-m", "project.weeks", "--week", "24",
                                                 "--output", str(evidence)])
    finally:
        compose("stack-cleanup", "down", "--volumes", "--rmi", "local")


def main():
    root = Path(".lab/oncall").resolve()
    root.mkdir(parents=True, exist_ok=True)
    evidence = Path(mkdtemp(prefix="run-", dir=root))
    print(f"Evidence directory: {evidence}", flush=True)
    with TemporaryDirectory(prefix="workspace-", dir=evidence) as directory:
        work = Path(directory)
        work.chmod(0o755)  # Allow the container's non-root exporter to read synthetic data via the read-only mount.
        run_incident(work, evidence)
    print("Drill passed and the isolated stack was removed.", flush=True)


if __name__ == "__main__":
    main()
