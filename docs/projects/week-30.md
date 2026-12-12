# Study week 7 · Supporting lab 30 · Event-time windows and replay

Use the worked example for the [Week 7 production exercise](../production-exercises.md#week-7). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/29-capstone.md#week-30-replay-the-stream-and-serve-a-result) · [Worked pipeline](../../project/weeks/w30.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 30 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/30` and compare the result table with `GET /api/weeks/30` and `.lab/studio/week-30.json`. Check that the API returns week 30 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

A file simulates a single ordered click stream. The first pass persists four offsets, the resumed pass skips those four, and full replay skips all eight. Durable decisions are five accepted, one duplicate, one invalid, and one late. The raw accepted-event aggregation reconciles with the SQLite window sink.

At 10:00 UTC, P1 has two views and P2 has one. At 10:10, P1 has one, and at 10:20, P2 has one. The first three rows are finalized and the last window remains open.

## Independent project

### Museum gallery entry feed

A floor supervisor needs recent gallery entries to plan staff coverage. Create ordered synthetic NDJSON with `event_id,gallery_id,event_time_utc,received_at_utc,direction`. Define fixed ten-minute windows, two minutes of lateness, and a partition and offset identity. Include duplicate, malformed, in-tolerance out-of-order, and too-late events.

- Persist decisions, window counts, and offsets in SQLite. Commit each offset with its aggregate effect. Reconcile window rows by independently aggregating accepted events.
- Expose bounded gallery and time filters through a GET endpoint. Show open and finalized entry counts plus feed status in a screen staff can use during a shift.
- Use independent expectations for at least two windows, then interrupt halfway and restart. Verify the accepted and quarantined decision counts and show the retry produces the same windows without incrementing entries twice.
- Deploy one writer and a read-only web process. Record checkpoint recovery steps, broker or file assumptions, and how to alert if the source is idle while an open window remains.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
