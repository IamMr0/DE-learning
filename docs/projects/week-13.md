# Study week 5 · Lab 13 · Workflow orchestration

Complete the [Week 5 production exercise](../production-exercises.md#week-5) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/13-processing.md#week-13-scheduling-retries-and-backfills)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 13 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w13.py). Its local scheduler simulation calls real extract, publish, and reconcile tasks in dependency order. The first date reconciles to 3,000 cents. On the second date a missing input blocks publish and reconcile. The next attempt reaches publish and rolls it back, still blocking reconcile. The final two attempts both return 3,250 cents. The intentional publish failure logs a failed run to stderr.

For Airflow, use the lesson's two `airflow dags test` commands. Verify that each logical interval selects the same source data as the studio pipeline. A remote worker needs a shared durable artifact location for the manifest handed to the publish task.

### Intensive schedule · Airflow service

The intensive schedule requires a running Airflow scheduler to execute the retail DAG. Use the lesson's Airflow installation and environment settings, then set `AIRFLOW_HOME` and `DE_LAB_DIR` to fresh lab directories for the service run. In a private exercise copy, pass `fail=logical_date == "2025-01-02"` to `batch.publish` from the DAG's `load_date` task to inject a failure before commit. Start `airflow standalone` and open its UI at `http://localhost:8080`. Unpause `retail_daily` and create a backfill for the two fixture intervals, January 1–2, 2025 UTC, with one active backfill run at a time.

Inspect the task attempts and blocked reconciliation in the UI. Remove the fault, let Airflow reload the DAG, and reprocess only January 2 using the failed-run backfill option. Capture the successful runs and use `python -m project --work "$DE_LAB_DIR" sales` to verify 3,000 and 3,250 cents for the respective intervals. The local dependency runner remains available for the regular schedule's independent attendance project. [Airflow quick start](https://airflow.apache.org/docs/apache-airflow/3.1.5/start.html) · [Airflow backfill](https://airflow.apache.org/docs/apache-airflow/3.1.5/core-concepts/backfill.html)

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/13` and open `/weeks/13`. Verify that the API returns `week: 13` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Required cloud storage access drill

Run this drill in study week 5. It uses the pinned RustFS S3-compatible service in a dedicated Docker Compose project. The API is available on `http://127.0.0.1:19000`. The commands use synthetic data and lab-only credentials, with no cloud account or billable resources.

From the repository root, with Docker running, start the service, seed the objects and run the reader checks.

```sh
docker compose -f project/integrations/storage_access/compose.yaml up -d --wait storage
docker compose -f project/integrations/storage_access/compose.yaml run --rm seed
docker compose -f project/integrations/storage_access/compose.yaml run --rm verify
```

The seed command creates the private `retail-storage-drill` bucket, uploads one raw order and one curated daily-sales artifact, and attaches a reader policy granting only `s3:GetObject` on `validated/*`. The verify container receives only the reader credentials and sends its anonymous probe without a signature. [Reader policy](../../project/integrations/storage_access/reader-policy.json)

| Request | Expected evidence |
| --- | --- |
| Admin reads `raw/orders.csv` | HTTP 200 and bytes equal the seed fixture. This establishes that the raw key exists before the denial check. |
| Reader reads `validated/daily-sales.csv` | HTTP 200, 38 bytes, SHA-256 `c91504972ab49aeda1545cbf275e46a5c55870bf4e8b7e9af7c3e2db23c6eff6`. |
| Reader reads `raw/orders.csv` | HTTP 403 with S3 `AccessDenied`. |
| Anonymous client reads `validated/daily-sales.csv` | HTTP 403 with S3 `AccessDenied`. |
| Reader lists bucket objects | HTTP 403 with S3 `AccessDenied`. |

Save the command output in `learner/week-05/evidence.md`. Remove the dedicated service and its data volume, including both objects, the lab user and its policy. `ps` should list no containers and `volumes` should list no volumes for this project. Capture this teardown output as well.

```sh
docker compose -f project/integrations/storage_access/compose.yaml down --volumes
docker compose -f project/integrations/storage_access/compose.yaml ps -a
docker compose -f project/integrations/storage_access/compose.yaml volumes
```

### Map the policy to cloud IAM

| Provider | Equivalent access boundary |
| --- | --- |
| AWS S3 | Attach `s3:GetObject` for the `validated/*` object ARN to a workload role and grant `s3:ListBucket` separately only if discovery is needed. Enable S3 Block Public Access. The AWS Terraform example defines the bucket, public access block, default encryption and reader policy document. A workload role would still need to be created and bound. [AWS Terraform example](../../project/infra/aws/main.tf) · [S3 actions and resources](https://docs.aws.amazon.com/service-authorization/latest/reference/list_s3.html) · [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) |
| Azure Blob Storage | Use a Microsoft Entra managed identity with a Blob Data Reader role assignment conditioned on the `validated/` blob path. Handle the list suboperation explicitly because listing checks a request prefix. Disallow anonymous blob access at the storage account. [Azure ABAC examples](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-auth-abac-examples) · [Anonymous access](https://learn.microsoft.com/en-us/azure/storage/blobs/anonymous-read-access-prevent) |
| Google Cloud Storage | Bind a service account with `storage.objects.get` and a `resource.name` condition for the curated object prefix. Enable uniform bucket-level access and public access prevention. `storage.objects.list` is a bucket-level permission and needs separate design. [Cloud Storage IAM conditions](https://docs.cloud.google.com/storage/docs/access-control/iam#conditions) · [Public access prevention](https://docs.cloud.google.com/storage/docs/public-access-prevention) |

The measured result covers the local S3 authorization and object integrity checks. Role assumption and token lifetime, organization-level guardrails, managed encryption, and provider audit logs require separate cloud evidence. For cost and recovery mapping, use [Lab 12](week-12.md).

## Independent project · Workshop attendance backfill

A training coordinator needs daily attendance reports that still work after a vendor delivers a file late. Write two CSV exports with `session_id,attendee_id,attendance,session_started_at`. On day one seed two distinct present attendees and one identical duplicate. On day two seed one present attendee and one absent attendee. Include a second day-two file with an invalid attendance state.

Use Airflow or a local dependency runner with explicit logical intervals and bounded retries. Stage an immutable input artifact per interval, validate it, replace that interval in SQLite, and independently reconcile the present count. Persist task status and attempt number. Expose `GET /api/attendance?date=...` and a page with the count, stage status and last successful publication for the selected date.

### Acceptance and operations

- Backfill the two days and compare counts of 2 and 1 to a query over the CSV records. Rerun day one and verify no additional publication rows or attendance.
- Remove day two's source before one attempt and verify that both downstream tasks are blocked. With input restored, inject a sink failure between writing rows and committing, then verify reconciliation does not run and earlier results remain visible.
- Deploy the runner and API against the same durable data location. Demonstrate a targeted day-two retry to an operator using the interval and attempt shown in the UI. Record how the runner avoids concurrent copies of the same publication.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
