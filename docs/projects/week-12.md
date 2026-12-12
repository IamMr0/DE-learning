# Study week 5 · Supporting lab 12 · Cloud workload mapping

Use the worked example for the [Week 5 production exercise](../production-exercises.md#week-5). The independent build below is additional practice.

[Course lesson](../course/07-storage.md#week-12-cloud-architecture-and-cost)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 12 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w12.py). It extracts a four-row retail partition and copies its checksummed input to a separate local standby directory. An injected worker failure rolls back the attempted publish. The zone-loss simulation removes the primary raw manifest and verifies that the standby can publish and reconcile 3,250 cents. The dashboard also shows 1.50 for storage, 9.00 for scan, 2.00 for compute, and 0.50 for egress, totaling 13.00 in an illustrative currency.

Compare the local manifest and replica path to your lesson's cloud diagram. Identify which identity would write the primary, which would read the replica, and which check would detect a stale replica. The monthly rates are illustrative.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/12` and open `/weeks/12`. Verify that the API returns `week: 12` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · District heating energy summaries

A district heating operator needs daily energy use and a budget estimate for running the reporting pipeline. Use a CSV with `reading_id,zone,read_at_utc,heat_kwh`, where each value describes energy consumed during a metered interval. Create four unique rows across two UTC days. On day one use 120 and 80 kWh in zone east. On day two use 50 kWh in east and 70 in west. Supply a separately checksummed day-two replica. Use a local rate sheet with 20 GiB-month at 0.025, 0.5 TiB scan at 5, 8 compute hours at 0.25, and 3 GiB egress at 0.10. Label currency, rate date, region assumption, retention, and billable units.

Stage raw partitions in primary and replica directories. Build an idempotent load into SQLite for daily zone totals and cost assumptions. Expose `GET /api/heat-report?date=...` and a page with daily totals, publication or recovery state, and cost components. Map the pipeline to AWS, Azure, and Google Cloud with one owner per component, identity scopes, network access, and monitoring.

### Acceptance and operations

- The API and page show 200 kWh for day one east and 120 kWh for day two across both zones. The monthly estimate is 5.30, traceable to usage multiplied by rates.
- Interrupt a worker before committing day two, then recover once from the replica with the primary unavailable. Verify one result per date and zone. Repeat with a bad replica checksum and confirm publication is blocked with the last good result visible.
- Include deployment roles for ingestion, replica recovery, and a read-only API. Verify that the API identity cannot write artifacts in the staging design. Document recovery steps and a cleanup inventory covering data, schedules, identities, and cost-bearing resources.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
