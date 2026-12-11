"""Reproduce a portfolio snapshot from clean state and detect damaged evidence."""

import platform
from pathlib import Path
from tempfile import mkdtemp

from project.__main__ import capstone
from project.io import atomic_write, json_text, sha256_hex
from project.workload import check


def stable_snapshot(report):
    batch_counts = [
        {key: report[key] for key in ("date", "raw", "accepted", "duplicate", "rejected")}
        for report in report["batch"]
    ]
    return json_text({
        "products": report["products"],
        "batch": batch_counts,
        "sales": report["sales"],
        "stream_counts": report["stream"]["counts"],
        "windows": report["stream"]["windows"],
    }) + "\n"


def bundle_matches(path, digest):
    return sha256_hex(path.read_bytes()) == digest


def run(work: Path) -> dict:
    work = Path(mkdtemp(prefix="reproduction-", dir=work))
    clean = work / "clean"
    original = capstone(clean)
    rerun = capstone(clean)
    second = capstone(work / "second-clean")
    snapshot = stable_snapshot(original)
    check("same-directory business results", stable_snapshot(rerun), snapshot)
    check("second clean directory business results", stable_snapshot(second), snapshot)
    report_digest = sha256_hex(Path(original["report"]).read_bytes())
    check("second clean report bytes", bundle_matches(Path(second["report"]), report_digest), True)

    evidence = work / "published-evidence.json"
    digest = sha256_hex(snapshot.encode("utf-8"))
    atomic_write(evidence, snapshot + "damaged")
    check("simulated damaged evidence fails verification", bundle_matches(evidence, digest), False)
    atomic_write(evidence, stable_snapshot(second))
    check("clean reproduction repairs evidence", bundle_matches(evidence, digest), True)
    atomic_write(work / "reproduction.json", json_text({
        "python": platform.python_version(), "evidence_sha256": digest, "html_sha256": report_digest,
    }) + "\n")
    return {
        "title": "Reproduce a retail portfolio release",
        "summary": "Two clean runs and one repeat agree on durable metrics. Clean reproduction repairs a simulated damaged evidence export.",
        "columns": ["Evidence", "Observed"],
        "rows": [
            ["Stable evidence SHA-256", digest],
            ["Independent clean run HTML", "Matched"],
            ["Total gross sales (cents)", sum(row["gross_sales_cents"] for row in second["sales"])],
            ["Window rows", len(second["stream"]["windows"])],
            ["Damaged export", "Detected and recovered"],
        ],
    }
