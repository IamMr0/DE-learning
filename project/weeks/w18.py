"""Smoke-test the packaged batch entry point with isolated runtime directories."""

import json
import subprocess
import sys
from pathlib import Path

from project.io import DATES, atomic_write


def invoke(runtime, *arguments):
    return subprocess.run(
        [sys.executable, "-m", "project", "--work", str(runtime.resolve()), *arguments],
        cwd=Path(__file__).resolve().parents[2],
        capture_output=True, encoding="utf-8", check=False,
    )


def successful(runtime, *arguments):
    result = invoke(runtime, *arguments)
    result.check_returncode()
    return json.loads(result.stdout)


def run(work: Path) -> dict:
    baseline = successful(work / "baseline", "demo")["sales"]
    runtime = work / "job"
    failed = invoke(runtime, "publish", DATES[0])
    if not failed.returncode or "FileNotFoundError" not in failed.stderr or "manifest.json" not in failed.stderr:
        raise RuntimeError("the job did not fail for the missing extraction manifest")
    atomic_write(work / "failed-job.log", failed.stderr)
    recovered = successful(runtime, "demo")["sales"]
    if baseline != recovered or [row["gross_sales_cents"] for row in recovered] != [3000, 3250]:
        raise RuntimeError("isolated entry point returned different sales after recovery")
    return {
        "title": "Batch job entry point and recovery",
        "summary": "Local subprocess deployment simulation. A missing input manifest causes a nonzero exit. Running with the intended pipeline command restores both dates.",
        "columns": ["Probe", "Exit status", "Jan 1 gross (cents)", "Jan 2 gross (cents)"],
        "rows": [
            ["Baseline demo", 0, *[row["gross_sales_cents"] for row in baseline]],
            ["Publish with missing manifest", failed.returncode, "—", "—"],
            ["Recovered demo", 0, *[row["gross_sales_cents"] for row in recovered]],
        ],
    }
