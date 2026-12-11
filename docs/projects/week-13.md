# Week 13 · Workflow orchestration

[Course lesson](../course/13-processing.md#week-13-scheduling-retries-and-backfills)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 13 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w13.py). Its local scheduler simulation calls real extract, publish, and reconcile tasks in dependency order. The first date reconciles to 3,000 cents. On the second date a missing input blocks publish and reconcile. The next attempt reaches publish and rolls it back, still blocking reconcile. The final two attempts both return 3,250 cents. The intentional publish failure logs a failed run to stderr.

For Airflow, use the lesson's two `airflow dags test` commands. Verify that each logical interval selects the same source data as the studio pipeline. A remote worker needs a shared durable artifact location for the manifest handed to the publish task.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/13` and open `/weeks/13`. Verify that the API returns `week: 13` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Workshop attendance backfill

A training coordinator needs daily attendance reports that still work after a vendor delivers a file late. Write two CSV exports with `session_id,attendee_id,attendance,session_started_at`. On day one seed two distinct present attendees and one identical duplicate. On day two seed one present attendee and one absent attendee. Include a second day-two file with an invalid attendance state.

Use Airflow or a local dependency runner with explicit logical intervals and bounded retries. Stage an immutable input artifact per interval, validate it, replace that interval in SQLite, and independently reconcile the present count. Persist task status and attempt number. Expose `GET /api/attendance?date=...` and a page with the count, stage status and last successful publication for the selected date.

### Acceptance and operations

- Backfill the two days and compare counts of 2 and 1 to a query over the CSV records. Rerun day one and verify no additional publication rows or attendance.
- Remove day two's source before one attempt and verify that both downstream tasks are blocked. With input restored, inject a sink failure between writing rows and committing, then verify reconciliation does not run and earlier results remain visible.
- Deploy the runner and API against the same durable data location. Demonstrate a targeted day-two retry to an operator using the interval and attempt shown in the UI. Record how the runner avoids concurrent copies of the same publication.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
