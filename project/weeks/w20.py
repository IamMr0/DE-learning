"""Simulate isolated Terraform state, no-op apply, drift, and teardown."""

import json
from pathlib import Path

from project.io import atomic_write, json_text, sha256_hex


def fingerprint(path):
    return sha256_hex(path.read_bytes()) if path.exists() else None


def plan(resource, state, desired):
    expected = sha256_hex(desired.encode("utf-8"))
    if not state.exists():
        return "create"
    recorded = json.loads(state.read_text(encoding="utf-8"))["sha256"]
    return "no changes" if fingerprint(resource) == recorded == expected else "replace"


def apply(resource, state, desired):
    atomic_write(resource, desired)
    atomic_write(state, json_text({"sha256": fingerprint(resource)}))


def run(work: Path) -> dict:
    dev = work / "dev" / "manifest.json"
    dev_state = dev.with_name("state.json")
    dev_config = json_text({"environment": "dev", "dataset": "retail"})
    prod = work / "prod" / "manifest.json"
    prod_state = prod.with_name("state.json")
    prod_config = json_text({"environment": "prod", "dataset": "retail"})

    initial = plan(dev, dev_state, dev_config)
    apply(dev, dev_state, dev_config)
    apply(prod, prod_state, prod_config)
    converged = plan(dev, dev_state, dev_config)
    atomic_write(dev, json_text({"environment": "dev", "dataset": "external-edit"}))
    drift = plan(dev, dev_state, dev_config)
    apply(dev, dev_state, dev_config)
    repaired = plan(dev, dev_state, dev_config)
    dev.unlink()
    dev_state.unlink()
    prod_result = plan(prod, prod_state, prod_config)
    if (initial, converged, drift, repaired, prod_result) != (
        "create", "no changes", "replace", "no changes", "no changes",
    ) or dev.exists() or dev_state.exists():
        raise RuntimeError("infrastructure state did not converge or production was affected")
    return {
        "title": "Desired state and drift",
        "summary": "Local IaC simulation. A changed file triggers replacement, repair converges, and dev teardown leaves separate prod state and resource intact.",
        "columns": ["Phase", "Environment", "Plan or outcome"],
        "rows": [
            ["Initial plan", "dev", initial],
            ["After apply", "dev", converged],
            ["After external edit", "dev", drift],
            ["After repair", "dev", repaired],
            ["After teardown", "dev", "resource and state removed"],
            ["After dev teardown", "prod", prod_result],
        ],
    }
