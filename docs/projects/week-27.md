# Study week 9 · Supporting lab 27 · Temporal features and leakage audits

Use the worked example for the [Week 9 production exercise](../production-exercises.md#week-9). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/25-serving.md#week-27-features-labels-and-point-in-time-data) · [Worked pipeline](../../project/weeks/w27.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 27 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/27` and compare the result table with `GET /api/weeks/27` and `.lab/studio/week-27.json`. Check that the API returns week 27 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The purchase experiment persists a digested training dataset and evaluates a small logistic baseline. The time split has 144 training, 80 validation, and 128 test examples. The test Brier score is 0.22674 for the logistic model and 0.24090 for the constant baseline.

A separate synthetic SQL fixture stores event day and available day. For day 17, event time alone counts two purchases while only one was available at prediction. On day 18, both counts are three. The audit checks the corrected feature and the later recovery of the delayed purchase.

## Independent project

### Bakery stockout training dataset

A bakery production planner wants to predict whether a product will stock out on the following trading day. Create at least 35 synthetic days for several products with `product_key,event_at_utc,available_at_utc,kind,units`. Include order and stockout events and one prior-day order available only after the next prediction cutoff.

- Specify the prediction cutoff, seven-day trailing order count, and next-trading-day label. Build temporal examples in SQLite or versioned files, guard both event and availability times, and leave a label-horizon gap between splits.
- Expose split counts, named baseline metrics, and feature-audit results through a GET endpoint and training-data dashboard. Include the reference time for each audited feature.
- For a known cutoff with two eligible event times and one late availability, independently verify the feature is one. Recompute after availability and verify the order contributes if still inside the trailing window. Deliberately omit the availability predicate and demonstrate a failing validation.
- Schedule the training build with a defined source cutoff and publish a dataset identifier. Document when to rebuild after delayed deliveries and how to verify a model only reads a compatible dataset.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
