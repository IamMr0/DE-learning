"""A deterministic training dataset, logistic baseline, and versioned scoring."""

import json
import math
from hashlib import sha256
from pathlib import Path
from random import Random

from project.io import atomic_write, json_lines, json_text

FEATURES = ("purchases_7d",)
SEED = 77
HORIZON = 7
MODEL_KIND = "logistic-1d-v1"


def synthetic_activities():
    rng = Random(SEED)
    return {
        f"C{customer:02d}": {day for day in range(70) if rng.random() < 0.02 + customer * 0.014}
        for customer in range(16)
    }


def feature_at(activity, as_of, knowledge_through=None):
    knowledge_through = as_of if knowledge_through is None else knowledge_through
    if knowledge_through > as_of:
        raise ValueError("future activity cannot be used in a feature")
    return sum(as_of - 6 <= day <= knowledge_through for day in activity)


def examples():
    result = []
    for customer, activity in synthetic_activities().items():
        for as_of in range(7, 63, 2):
            if as_of <= 23:
                split = "train"
            elif 31 <= as_of <= 39:
                split = "validation"
            elif 47 <= as_of:
                split = "test"
            else:
                continue  # Gaps keep label windows on their side of each split.
            result.append({
                "customer_id": customer, "as_of_day": as_of, "split": split,
                "purchases_7d": feature_at(activity, as_of),
                "label": int(any(as_of < day <= as_of + HORIZON for day in activity)),
            })
    return result


def sigmoid(value):
    bounded = max(-60, min(60, value))
    return 1 / (1 + math.exp(-bounded))


def fit(rows):
    intercept = weight = 0.0
    for _ in range(250):
        residuals = [(sigmoid(intercept + weight * row["purchases_7d"]) - row["label"],
                      row["purchases_7d"]) for row in rows]
        intercept -= 0.15 * sum(error for error, _ in residuals) / len(rows)
        weight -= 0.15 * sum(error * feature for error, feature in residuals) / len(rows)
    return intercept, weight


def evaluate(rows, intercept, weight):
    scores = [sigmoid(intercept + weight * row["purchases_7d"]) for row in rows]
    labels = [row["label"] for row in rows]
    return {
        "rows": len(rows),
        "accuracy": round(sum((score >= 0.5) == label for score, label in zip(scores, labels)) / len(rows), 5),
        "brier": round(sum((score - label) ** 2 for score, label in zip(scores, labels)) / len(rows), 5),
    }


def train(work):
    rows = examples()
    payload = json_lines(rows)
    dataset_id = sha256(payload.encode("utf-8")).hexdigest()
    atomic_write(work / "ml" / "datasets" / f"{dataset_id}.jsonl", payload)
    training = [row for row in rows if row["split"] == "train"]
    intercept, weight = fit(training)
    prevalence = sum(row["label"] for row in training) / len(training)
    artifact = {
        "dataset_id": dataset_id, "model_kind": MODEL_KIND, "seed": SEED, "horizon_days": HORIZON,
        "trainer_code_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "features": list(FEATURES), "intercept": intercept, "weight": weight,
        "training_feature_mean": round(sum(row["purchases_7d"] for row in training) / len(training), 5),
        "metrics": {split: evaluate([row for row in rows if row["split"] == split], intercept, weight)
                    for split in ("train", "validation", "test")},
        "constant_test_brier": round(sum((prevalence - row["label"]) ** 2 for row in rows if row["split"] == "test")
                                    / sum(row["split"] == "test" for row in rows), 5),
    }
    serialized = json_text(artifact)
    model_id = sha256(serialized.encode("utf-8")).hexdigest()
    atomic_write(work / "ml" / "models" / f"{model_id}.json", serialized)
    return {"model_id": model_id, **artifact}


def load_artifact(work, model_id):
    if len(model_id) != 64 or any(letter not in "0123456789abcdef" for letter in model_id):
        raise ValueError("invalid model ID")
    payload = (work / "ml" / "models" / f"{model_id}.json").read_bytes()
    if sha256(payload).hexdigest() != model_id:
        raise ValueError("model checksum mismatch")
    artifact = json.loads(payload)
    if artifact["model_kind"] != MODEL_KIND or tuple(artifact["features"]) != FEATURES:
        raise ValueError("unsupported model schema")
    return artifact


def score(work, model_id, values):
    artifact = load_artifact(work, model_id)
    if set(values) != set(FEATURES):
        raise ValueError("wrong feature names")
    purchases = values["purchases_7d"]
    if type(purchases) is not int or not 0 <= purchases <= 7:
        raise ValueError("purchases_7d must be an integer from 0 to 7 for this fixture")
    probability = sigmoid(artifact["intercept"] + artifact["weight"] * purchases)
    return round(probability, 6)


def detect_drift(work, model_id, counts):
    if not counts or any(type(count) is not int or not 0 <= count <= 7 for count in counts):
        raise ValueError("batch requires valid purchases_7d counts")
    baseline = load_artifact(work, model_id)["training_feature_mean"]
    observed = sum(counts) / len(counts)
    return {"training_mean": baseline, "batch_mean": observed, "flagged": abs(observed - baseline) > 1}
