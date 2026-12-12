# Study week 10 · Supporting lab 29 · Batch backfill and correction

Use the worked example for the [Week 10 production exercise](../production-exercises.md#week-10). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/29-capstone.md#week-29-backfill-and-publish-the-batch-path) · [Worked pipeline](../../project/weeks/w29.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 29 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/29` and compare the result table with `GET /api/weeks/29` and `.lab/studio/week-29.json`. Check that the API returns week 29 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The backfill loads both UTC dates from checksummed raw inputs and reconciles baseline sales against the normalized SQL seed. January 1 has three accepted lines, one duplicate, and 3,000 cents. January 2 has three accepted lines, one rejection, and 3,250 cents.

A simulated late correction gives the rejected line a 750-cent price. Both correction runs converge to four accepted lines, three completed orders, and 4,000 cents for January 2. January 1 stays at 3,000 cents. The corrected warehouse breakdown reconciles to the daily result.

## Independent project

### Ticket settlement for a regional cinema chain

A finance analyst needs per-day recognized ticket revenue. Use a CSV of `ticket_id,venue_code,settled_at_utc,event_type,amount_cents,revision`, a separate venue dimension, two dates, an exact repeated row, an invalid value, and a later valid revision for the invalid ticket. Specify whether refunds use negative amounts and what constitutes a duplicate versus a conflict.

- Ingest checksummed partitions and transactionally replace the selected date in SQLite or PostgreSQL. Preserve audit counts and verify the dimension join. Reconcile with an independently computed raw-input total.
- Publish a daily settlement endpoint and a screen showing revenue, accepted and rejected counts, and coverage of the backfill.
- Use 1,200 and 800 cents from two valid tickets on day one, 900 on day two, and a 300-cent late correction on day two. Verify totals of 2,000 and 1,200 after correction, including after rerun. Exercise a failed publish and confirm the previous partition remains readable.
- Deploy the pipeline with a dedicated writer, document date-scoped repair, and prove via the API that the untouched date stays available throughout the repair.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
