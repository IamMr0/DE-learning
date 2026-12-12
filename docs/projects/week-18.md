# Study week 6 · Supporting lab 18 · Container and Kubernetes jobs

Use the worked example for the [Week 6 production exercise](../production-exercises.md#week-6). The independent build below is additional practice.

[Course lesson](../course/13-processing.md#week-18-containers-and-cluster-orchestration)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 18 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w18.py). The deployment simulation starts the existing `python -m project` entry point as a separate process. A publish command in an empty runtime exits with status 1 and logs a missing manifest. The intended pipeline command then populates that runtime. Both independent successful runs publish 3,000 and 3,250 cents.

Use the lesson to compare the Docker Compose worker and kind Job. Look for the same totals in their logs, then run the lesson's failing Job and inspect its termination and missing manifest error. A Job must finish successfully to publish. For a long-running API, check readiness separately and use a durable artifact location reachable from that service.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/18` and open `/weeks/18`. Verify that the API returns `week: 18` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Municipal parking occupancy export

A city parking team needs a containerized nightly export of garage occupancy. Supply a CSV with `snapshot_at_utc,garage_id,occupied,capacity`. Use A with 30 occupied of 100 and B with 20 of 50 on day one, and A with 50 of 100 and B with 25 of 50 on day two. Supply an input path and output location as runtime config.

Build a versioned worker image. Run the same command in Compose and a Kubernetes Job. Validate the input and write date-keyed aggregates to a persisted SQLite database or an atomically published manifest. Expose `GET /api/parking?date=...` and a page with counts, occupancy percentages and the last successful run. Keep the API service separate from the finite export job.

### Acceptance and operations

- Both job runtimes publish 50 of 150 on day one and 75 of 150 on day two. Confirm that the API and page agree and can read the result after the worker is gone.
- Run a Job with a missing input setting. It must fail visibly in logs and leave the prior snapshot readable. Restore the configuration and verify a retry succeeds. Run the same date again and compare the stored counts.
- Record the image tag or digest, runtime configuration, volume permissions, Job completion condition and API readiness check. Show the operator commands for checking events and logs and cleaning up disposable resources.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
