# Study week 8 · Lab 23 · Versioned contracts and lineage

Complete the [Week 8 production exercise](../production-exercises.md#week-8) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Weekly project guide](README.md) · [Course lesson](../course/19-operations.md#week-23-contracts-quality-metadata-and-lineage) · [Worked pipeline](../../project/weeks/w23.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 23 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/23` and compare the result table with `GET /api/weeks/23` and `.lab/studio/week-23.json`. Check that the API returns week 23 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The click feed produces a persisted quality report and a versioned status artifact. The job quarantines fixture lines 4 and 6, which are a duplicate and malformed JSON, then validates the six remaining messages. A simulated numeric product ID blocks candidate publication and preserves the prior artifact. The corrected candidate passes the gate.

Sales come from a separate pipeline. The lineage record maps `gross_sales_cents` to quantity, unit price, and status. The January 2 SQLite total reconciles to 3,250 cents from the verified raw partition.

## Required on-call production drill

Run this local exercise as part of Study Week 8. It uses the [Lab 21 freshness incident](week-21.md) and the same [Prometheus rules](../../project/observability/alerts.yml). The SLO measures seconds since the last successful **publication** for UTC partition `2025-01-02`. The alert fires after the age exceeds 600 seconds for one minute. The partition is configured on the exporter. The batch log and audit table carry the run ID for diagnosis.

From the repository root, with Python, a local Docker engine, and Docker Compose available, run the [drill runner](../../project/observability/oncall_drill.py). Allow about two minutes after the containers start, plus any first-run pulls or builds.

```text
python -m project.observability.oncall_drill
```

The runner prints a loopback Prometheus URL and an evidence directory under `.lab/oncall/run-*/`. It creates a unique Compose project, a temporary batch workspace, and a fresh PostgreSQL instance without a published port. The metrics exporter mounts the incident workspace read-only. The runner removes its stack and temporary workspace on exit and keeps the evidence. While the stack runs, query `retail_batch_age_seconds{job="retail"}`, `retail_batch_runs_total{job="retail"}`, and `ALERTS{alertname="RetailBatchStale"}` in Prometheus.

| Checkpoint | Operator decision and evidence |
| --- | --- |
| Good | Confirm the exporter is up and the alert is inactive. The approved January 2 snapshot has 3,150 cents and January 1 has 3,000 cents. |
| Stale | Stage the standard fixture, which corrects one price. The drill ages the prior success timestamp in the isolated SQLite audit, then uses `publish --fail` to roll back before commit. Inspect `02-stale.json` and `failed-publish.log`. Match the failed run ID and partition and verify that both published totals still match the approved baseline. |
| Alert | Check `03-pending.json` and `04-firing.json`. The stale alert graduates from pending to firing with one failed run. Verify the exporter is still up and its availability alert is inactive. |
| Targeted rerun | Publish only `2025-01-02` from the verified staged raw partition. Reconcile it to **3,250 cents and two completed orders**. Confirm the age is below the threshold, the stale alert is inactive, and the failure remains in the history. Reconcile January 1 to 3,000 cents and confirm its published facts and run history are unchanged. |

The runner saves a log per batch operation. These commands show the diagnosis and recovery sequence, with `DRILL_WORK` pointing to an isolated batch workspace. During the automated run, let the runner handle the publish so the alert has time to fire.

```powershell
python -m project --work $env:DRILL_WORK health 2025-01-02
python -m project --work $env:DRILL_WORK sales
python -m project --work $env:DRILL_WORK publish 2025-01-02
python -m project --work $env:DRILL_WORK reconcile 2025-01-02
python -m project --work $env:DRILL_WORK reconcile 2025-01-01
```

Before closing the exercise, review two recovery controls that the runner checks in separate data stores.

- [Lab 22 · Least-privilege reporting](week-22.md). Inspect `postgres-access.log` for the aggregate read and raw-access denial. The SQL also verifies that the PostgreSQL reporting role has no write grant on the serving view.
- [Lab 24 · Suppression during restore](week-24.md). Inspect `week-24.json`. The old backup restores two rows, and replaying the external suppression ledger before publication brings the eligible count back to one. Verify that replaying the batch or the deletion request preserves suppression.

Save the checkpoint JSON and logs with your Study Week 8 evidence. [Recorded drill run](week-23-on-call-evidence.md)

## Independent project

### Recycling scale-ticket contract monitor

A municipal recycling analyst needs weekly inbound kilograms and evidence that each contractor's scale feed is usable. Generate JSON Lines with `ticket_id,received_at_utc,facility_code,material_code,net_kg`. Include two tickets of 120 and 80 kg, one repeated ID, and a second batch with a string weight. Specify ownership, uniqueness, units, required fields, and the policy for extra fields.

- Validate candidates against a versioned contract. Store quarantined records and safe reason codes in SQLite and transactionally promote a validated batch to the aggregate. Describe the lineage of kilograms by material.
- Expose published tonnage and quality counts with a GET endpoint. Show the accepted batch version, rejected count, age, and the owner for correction.
- Independently verify 200 kg after deduplication. Verify the string weight blocks publication under the active contract, recovers when corrected, and leaves a queryable decision record.
- Deploy the schema alongside the producer and reader as a versioned artifact. Demonstrate how the operator diagnoses a rejected contractor batch and rolls the reader back to its last compatible version.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
