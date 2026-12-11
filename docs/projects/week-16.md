# Week 16 · Kafka messaging and offsets

[Course lesson](../course/13-processing.md#week-16-messaging-and-kafka-offsets)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 16 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w16.py). A SQLite retained-log simulation supplies the eight retail payloads on one partition, while a separate SQLite sink persists outcomes. The first group reads four messages and stops after writing offset 3 to the sink. The next group offset stays at 3. Resume reads five records including one replay, and the independent audit group reads all eight. The final sink contains five accepted events, one duplicate, one late event and one malformed record at offset 5.

Run the lesson's Kafka exercise against a disposable topic and observe the reported replay of offset 3. For a partition assignment check, create a separate multi-partition topic and inspect assignments with the Kafka CLI. The course's real consumer expects one partition for ordered event time.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/16` and open `/weeks/16`. Verify that the API returns `week: 16` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Repair dispatch event log

A field service desk needs to track jobs without double-counting one when a consumer restarts. Write eight local JSONL messages containing six distinct `event_id` values, one repeat of a valid event ID, and one malformed record. Give the valid records `job_id,technician_id,status,emitted_at` and use `job_id` as the Kafka key. Include two status changes for the same job.

Use Kafka or a local retained-log simulation for the first pass. Persist consumer group progress and durable handling in SQLite. Store malformed records with source topic, partition and offset. Commit progress only after the database transaction. Expose `GET /api/dispatch-events` and a page with counts, last committed offsets, and failure location.

### Acceptance and operations

- Run a consumer to completion and verify six distinct accepted IDs, one duplicate and one malformed record. Have a second group read the same eight messages from the start.
- Stop the first consumer after sink commit and before progress commit. It must report replay on startup, advance progress past the interrupted record and leave the six accepted IDs unchanged.
- Give staging its own topic and consumer groups. Record partition assignments for two consumers if using Kafka. Verify that restarting the read-only API does not affect progress and document how to inspect a malformed message without republishing it.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
