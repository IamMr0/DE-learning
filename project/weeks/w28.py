"""Score a tracked model, catch drift, and reject a damaged deployment."""

from pathlib import Path

from project import ml
from project.io import atomic_write
from project.workload import check


def run(work: Path) -> dict:
    trained = ml.train(work)
    model_id = trained["model_id"]
    deployed = work / "active-model.txt"
    atomic_write(deployed, model_id + "\n")
    active_id = deployed.read_text(encoding="utf-8").strip()
    inputs = {"purchases_7d": 2}
    score = ml.score(work, active_id, inputs)
    drift = ml.detect_drift(work, active_id, [6, 7, 7])
    check("synthetic mean shift flagged", drift["flagged"], True)

    staging = work / "staging"
    atomic_write(staging / "ml" / "models" / f"{model_id}.json", "{}")
    try:
        ml.score(staging, model_id, inputs)
    except ValueError as error:
        if str(error) != "model checksum mismatch":
            raise
        decision = str(error)
    else:
        raise RuntimeError("invalid model candidate passed the deployment gate")
    retained_id = deployed.read_text(encoding="utf-8").strip()
    check("deployment still references known artifact", retained_id, model_id)
    check("repeat scoring uses retained model", ml.score(work, retained_id, inputs), score)
    return {
        "title": "Tracked model, drift, and deployment gate",
        "summary": "A local deployment pointer retains the known model when a simulated damaged candidate fails its checksum.",
        "columns": ["Check", "Result"],
        "rows": [
            ["Retained model ID", retained_id],
            ["Probability for two purchases", score],
            ["Training feature mean", drift["training_mean"]],
            ["Shifted batch feature mean", round(drift["batch_mean"], 6)],
            ["Drift threshold exceeded", "Yes" if drift["flagged"] else "No"],
            ["Candidate rejected", decision],
        ],
    }
