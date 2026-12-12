# Study week 8 · Supporting lab 21 · Monitoring and incident response

Use the worked example for the [Week 8 production exercise](../production-exercises.md#week-8). The independent build below is additional practice.

[Course lesson](../course/19-operations.md#week-21-observability-freshness-and-incident-response)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 21 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w21.py). A missing partition breaches the 600-second processing freshness objective. The simulated clock moves the last successful publication to age 601 seconds and an injected failure records a run ID while keeping prior sales visible. The targeted rerun resets freshness and independently reconciles 3,250 cents. The failure row's run ID matches the structured stderr log from that CLI invocation.

For the live monitoring check, run the lesson's Prometheus and exporter services, then query freshness and run counters. Confirm that exporter loss and overdue data have distinct alerts. Record the partition and run ID in logs and keep run IDs out of metric labels.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/21` and open `/weeks/21`. Verify that the API returns `week: 21` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Pharmacy fulfillment incident dashboard

A pharmacy fulfillment supervisor needs alerts when the operations dashboard is late. Use synthetic CSV with `date,site,order_id,state,source_arrived_at`. For a monitored date and site, seed three orders with two filled and one pending. Include a second date with one filled order and a hand-written clock timeline for missing data, healthy publication, breach and recovery.

Persist partition totals and a structured run audit in SQLite. Track time since successful publication against a ten-minute objective and expose source age separately. Supply a metrics endpoint and rules for sustained staleness and exporter failure. Implement `GET /api/fulfillment/health?date=...` and a dashboard with visible totals, last success, age and incident details.

### Acceptance and operations

- Missing partition shows no recent success. At age 601 seconds report a breach. Force publish failure before commit, link the failed run ID to the date and site, and keep the prior successful totals visible.
- Recover only the affected date and site, reconcile two filled orders, and verify that age drops below the threshold while the failure counter remains incremented. The separate date's totals stay unchanged.
- In staging, show that staleness and a stopped exporter route to distinct alert messages. Capture the incident timeline and a runbook with diagnostic query, targeted rerun, reconciliation and alert recovery evidence. Use bounded metric labels.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
