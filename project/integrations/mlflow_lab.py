"""Record the course's training run, metrics, and artifacts using local MLflow."""

import argparse
from pathlib import Path

import mlflow

from project.ml import train


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=Path(".lab/mlflow"))
    args = parser.parse_args()
    artifact = train(args.work)
    tracking_db = (args.work / "tracking.db").resolve().as_posix()
    mlflow.set_tracking_uri(f"sqlite:///{tracking_db}")
    mlflow.set_experiment("retail-learning")
    with mlflow.start_run() as run:
        mlflow.log_params({
            key: artifact[key] for key in ("model_id", "dataset_id", "model_kind", "seed", "trainer_code_sha256")
        })
        mlflow.log_metrics({f"{split}_{metric}": value
                            for split, metrics in artifact["metrics"].items() for metric, value in metrics.items()})
        mlflow.log_artifact(str(args.work / "ml" / "models" / f'{artifact["model_id"]}.json'))
        print("run", run.info.run_id, "model", artifact["model_id"])


if __name__ == "__main__":
    main()
