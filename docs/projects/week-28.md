# Study week 9 · Supporting lab 28 · Tracked model and deployment verification

Use the worked example for the [Week 9 production exercise](../production-exercises.md#week-9). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/25-serving.md#week-28-model-tracking-scoring-and-drift) · [Worked pipeline](../../project/weeks/w28.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 28 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/28` and compare the result table with `GET /api/weeks/28` and `.lab/studio/week-28.json`. Check that the API returns week 28 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The job tracks the dataset and model by digest and deploys a local model pointer. Two purchases score about 0.659053. The training feature mean is about 0.77778, while the shifted synthetic batch averages 6.666667 and triggers drift.

A simulated damage probe writes an invalid staged model at the expected digest address. The scorer rejects it and the saved deployment pointer still returns the prior valid score.

## Independent project

### Parcel-delay model release monitor

A dispatch supervisor wants route-delay scores with a reproducible release and a drift signal. Generate historical CSV rows with `parcel_key,as_of_utc,queue_depth,distance_km,delay_within_24h`, using synthetic data and two time-based training windows. Specify units and supported feature ranges.

- Train a small baseline and create two registered candidates. Persist the feature schema, versioned artifacts, evaluation metrics, and the active deployment pointer. Compute one documented drift indicator on a shifted fixture batch.
- Expose read-only batch scores, model version, and drift status through a bounded endpoint. Show the active release and latest batch in a dispatch monitor.
- Score the same sample twice and verify identical results with one model. Reject a staged artifact with corrupt bytes or the wrong schema, then prove the old release remains readable. Deploy a valid candidate, roll back, and verify the known prior scores.
- Build the scorer with pinned dependencies, give the serving process read-only artifact access, and record the verification and rollback procedure. Document follow-up for an alarm while labels are delayed.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
