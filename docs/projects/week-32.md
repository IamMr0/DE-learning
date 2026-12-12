# Study week 10 · Lab 32 · Clean release reproduction

Complete the [Week 10 production exercise](../production-exercises.md#week-10) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Weekly project guide](README.md) · [Course lesson](../course/29-capstone.md#week-32-reproduce-and-present-the-project) · [Worked pipeline](../../project/weeks/w32.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 32 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/32` and compare the result table with `GET /api/weeks/32` and `.lab/studio/week-32.json`. Check that the API returns week 32 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

Two independent work directories and one same-directory repeat produce the same stable evidence for counts, money, and windows. The report HTML bytes also agree between the clean runs. The snapshot excludes per-attempt metadata such as generated run IDs and replay attempt counts.

The published summary contains an evidence digest, 6,250 total cents, and four window rows. The drill corrupts a local evidence export, checks its digest, and restores it from the independent reproduction.

## Independent project

### Reproducible release for a neighborhood snow-clearance tracker

A municipal supervisor needs reliable street-segment completion by district after a storm. Create a route CSV with `segment_key,district,length_meters` and completion NDJSON with `pass_id,segment_key,completed_at_utc,received_at_utc,status`. Include two districts, one repeated pass, one unknown segment, and one segment with two completed passes.

- Ingest both sources, reconcile cleared length and unique completed segments, and store results and replay decisions in SQLite. Write a stable versioned evidence bundle and expose bounded aggregate and release-status endpoints.
- Build a screen with district totals, latest published cutoff, and build evidence. Tag the release and document a clean, pinned deployment with fixture generation, job schedule, and a signed-off validation procedure.
- Use segments of 400, 600, and 300 meters, with the first two cleared and the third pending. Verify 1,000 cleared meters and two unique completed segments even after a repeat pass. Compare two clean releases and a rerun. Corrupt a staged bundle and show how to regenerate good evidence while the last valid release remains served.
- Keep a five-minute walkthrough tracing one source pass to the UI. Include the contract, stable artifact digests, runtime versions, a performance observation from a stated workload, and a tested recovery runbook.

Before the existing recovery drill, set a **recovery time objective (RTO)** for restoring a correct, current publication and a **recovery point objective (RPO)** for the maximum input history you can lose. Record the fault time, last durable source checkpoint, recovery time and last reconciled source checkpoint. Compare elapsed time and any unrecoverable input interval with your targets. A stale screen that stays reachable marks continued availability; recovery finishes when the API and screen serve the expected cutoff and totals. If a target is missed, identify the slow or lossy step and retest one change.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
