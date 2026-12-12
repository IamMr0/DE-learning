# Study week 7 · Supporting lab 17 · Event-time processing and CDC

Use the worked example for the [Week 7 production exercise](../production-exercises.md#week-7). The independent build below is additional practice.

[Course lesson](../course/13-processing.md#week-17-event-time-windows-and-cdc)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 17 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w17.py). A failure at offset 3 rolls back before commit, so the next attempt sees three already committed offsets and continues from the failed record. With a five-minute lateness allowance, 10:11:00 is accepted on the cutoff and 10:10:59 is late. The 10:00 and 10:10 windows finalize with one and three views, and the open 10:20 window has one view. Full replay leaves counts unchanged. The local CDC example refuses a missing log offset, then applies an insert, update and delete through checkpoint 23, leaving two records.

Use the lesson's stream and CDC checks for separate runs with the existing fixtures. When running a connector, confirm its snapshot boundary and log retention are long enough for a stopped consumer to recover.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/17` and open `/weeks/17`. Verify that the API returns `week: 17` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Cold-chain sensor windows

A cold-chain team wants ten-minute counts of temperature excursions by device and a current device registry. Write JSONL with `reading_id,device_id,event_time,received_at,temp_c`. For one device, send event times at 10:01, 10:16, 10:12, 10:11, 10:10:59 and 10:26 UTC in that arrival order. Repeat the first reading immediately before 10:26. Use 9°C for each reading and define an excursion as above 8°C. Create a two-device registry snapshot at log offset 100, followed by a location update, one insert and one retirement at offsets 101–103.

Persist accepted IDs, event-time counts, watermark, source position and registry state in SQLite. Use a five-minute lateness budget and make the cutoff rule testable. Expose `GET /api/cold-chain/windows` and a page with window state, late records, and latest device checkpoint. Use stable device IDs so a registry update leaves historical windows traceable.

### Acceptance and operations

- The exact cutoff counts, the one-second-older reading is late, and a duplicate leaves totals unchanged. Finalized windows have 1 and 3 excursions, with 1 in the open window. SQL over accepted readings agrees.
- Interrupt before committing the cutoff reading and resume. A restart must converge to the same counts. Skip registry offset 101 and verify the checkpoint stays at 100. Restore the complete log and verify two devices remain at checkpoint 103.
- In staging, restart the consumer and API with the same persistent data. Document how an operator distinguishes late data from an offset gap and when to use a new registry snapshot.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
