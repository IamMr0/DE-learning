# Study week 10 · Supporting lab 31 · Incident rollback and access verification

Use the worked example for the [Week 10 production exercise](../production-exercises.md#week-10). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/29-capstone.md#week-31-recover-failed-runs-and-verify-access) · [Worked pipeline](../../project/weeks/w31.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 31 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/31` and compare the result table with `GET /api/weeks/31` and `.lab/studio/week-31.json`. Check that the API returns week 31 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

An injected batch failure after staging corrected data leaves the last published 3,250-cent result intact and records one failed run. A simulated future clock marks the partition stale. Retrying reconciles to 4,000 cents and returns to fresh health. The reporting interface denies the customer-column request.

A simulated crash before stream offset 2 commits leaves only offsets 0 and 1 durable. Retrying skips those two and reaches five accepted events. The week command should succeed and can emit the expected failed-batch audit log on stderr.

## Independent project

### Service incident console for an appliance repair network

An operations lead needs daily completed-job totals and intake status. Generate a CSV with `job_key,customer_ref,technician_region,completed_at_utc,billable_cents,revision` and an NDJSON intake feed with `event_id,job_key,event_time_utc,state`. Include three completed jobs, one revised amount, and five distinct intake events plus a replay.

- Persist daily aggregates, run audits, and event checkpoints in SQLite. Expose read-only publication health and aggregates through the API. Display lag and last-known counts with an operator-friendly stale state.
- Inject failure after replacing day data but before commit, then inject a stream failure just before the third offset commits. Compare the database, GET responses, and screen before and after replay. Verify customer references never reach the reader.
- Set first-day amounts to 1,100, 2,400, and 700 cents. Verify the committed 4,200 cents remains after failure, replacement of 700 with 900 yields 4,400 after repair, and the intake reaches five distinct events.
- Deploy with restricted writer credentials. Write an incident checklist covering alert, triage, retry, reconciliation, and access confirmation. Test the health probe with a simulated overdue clock.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
