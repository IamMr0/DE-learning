# Weekly full-stack data projects

Follow the [ten-week schedule](../learning-plan.md#the-ten-project-pairs) for the ten primary project pairs. Run the assigned probes in the supporting labs, complete the [weekly production exercise](../production-exercises.md), and record the [roadmap evidence](../roadmap-by-week.md). Each lab in this library has two products. Run the worked product, trace one input through its pipeline to the API and screen, and reproduce its result. Then build the independent assignment for a different user with a different data contract. Reuse the pipeline runner, interface components, and deployment setup to keep your time focused on the week's engineering problem.

## Run the reference product

From the repository root, publish a lab with Python 3.12 or later. The Python job runs in a fresh temporary directory and atomically replaces a single report in the output directory after validation. The web process reads published reports. A failed rebuild leaves the last published report available.

```powershell
python -m project.weeks --lab 1 --output .lab/studio
$env:STUDIO_DATA_DIR = (Resolve-Path .lab/studio).Path
cd studio
npm ci
npm run build
npm start
```

Open `http://localhost:3000/weeks/1` and compare it with `http://localhost:3000/api/weeks/1`. Run another week from a second terminal at the repository root. Use `python -m project.weeks --all` to publish the entire catalog. The [studio runbook](../../studio/README.md) covers deployment and configuration.

## Release the independent project

1. Identify the consumer and the decision your screen supports. Specify the source schema, business key, units, time semantics, and what should happen to invalid or late input. Use synthetic or openly licensed data.
2. Implement a reproducible ingest and transform job, a persistent output, a bounded API, and a screen that answers the consumer's question. Keep the independent source and outputs separate from the worked project's snapshots. Include usable empty, unavailable, and recovery states.
3. Write a fixture with independently calculated expected values. Exercise both the API and the rendered screen. Show that a retry preserves counts and that an interrupted publish leaves a readable previous version. Add the week's domain-specific failure check.
4. Build a release from a clean checkout with pinned dependencies. Document configuration, storage permissions, the access boundary, startup, and a health probe. Keep secrets outside source control. For sensitive inputs, verify that an unauthorized reader cannot retrieve them.
5. Supply a short operator runbook and measured evidence. Record input volume, elapsed time, a freshness or latency target, and the result of a restore or rollback. State the environment and workload used to qualify the release. Begin with a single-host private deployment and qualify wider deployments against their actual requirements.

Budget one session for the worked slice, several for the independent build, and one for a clean release and failure drill. The [weekly worker guide](../weekly-workers.md) gives the Orca coach's scope and prerequisites.

## Weekly handoff

For a weekly handoff, put the following in `learner/week-NN/evidence.md` alongside your independent implementation. Another learner should be able to use the same fixture and repeat the check from a clean checkout.

| Evidence | What to record |
| --- | --- |
| Reproduce | Study week, project name, revision, runtime versions, fixture path, startup command and verification command. |
| Reconcile | Independently calculated expected value, observed API and screen values, and the query or test that compares them. In Week 1 the library fixture yields North 2, South 1, total 3. |
| Recover | Injected failure, last good result, operator action, observed result after retry, and a second run proving replay preserves the total. |
| Explain | Assessed roadmap IDs, links to the evidence for each, and one trade-off or service behavior you could only simulate. |

## Choose a project pair

| Lab ID | Worked data product | Independent build |
| --- | --- | --- |
| 1 | [Trace a retail file over loopback](week-01.md) | Library drop-box handoff |
| 2 | [Classify and recover retail clicks](week-02.md) | Pump alarm triage |
| 3 | [Retail sales at order grain](week-03.md) | Ferry route occupancy |
| 4 | [Restore the retail source after rejected writes](week-04.md) | Museum equipment loans |
| 5 | [Extract and checkpoint a paged catalog](week-05.md) | Greenhouse inspection synchronization |
| 6 | [Publish and reconcile two retail partitions](week-06.md) | Water utility meter imports |
| 7 | [Attribute retail sales to a historical city](week-07.md) | School bus depot performance |
| 8 | [Repair a missed retail model correction](week-08.md) | Support response-time mart |
| 9 | [Prune retail events by date](week-09.md) | Wind farm telemetry explorer |
| 10 | [Read versioned retail sales snapshots](week-10.md) | City tree survey revisions |
| 11 | [Catalog cache expiry](week-11.md) | Library pickup desk |
| 12 | [Cloud workload and replica recovery](week-12.md) | District heating energy summaries |
| 13 | [Intervals, upstream faults and retry](week-13.md) | Workshop attendance backfill |
| 14 | [MapReduce skew and task retry](week-14.md) | Parcel scan sort-center workload |
| 15 | [Shuffle and broadcast joins](week-15.md) | Bike-share station usage |
| 16 | [Retained log and consumer recovery](week-16.md) | Repair dispatch event log |
| 17 | [Event-time cutoff and CDC recovery](week-17.md) | Cold-chain sensor windows |
| 18 | [Batch job entry point and recovery](week-18.md) | Municipal parking occupancy export |
| 19 | [Release gates for data and experiment inputs](week-19.md) | Transit rebate release gate |
| 20 | [Desired state and drift](week-20.md) | Museum exhibit inventory infrastructure |
| 21 | [Retail freshness incident](week-21.md) | Pharmacy fulfillment incident dashboard |
| 22 | [Least-privilege retail reporting](week-22.md) | Protected usage report for a language tutoring service |
| 23 | [Contract gate and sales lineage](week-23.md) | Recycling scale-ticket contract monitor |
| 24 | [Downstream suppression and backup restore](week-24.md) | Mailing-list suppression for a community arts center |
| 25 | [Gross sales by day and category](week-25.md) | Bike-share fee dashboard |
| 26 | [Reverse ETL delivery and reconciliation](week-26.md) | Maintenance work queue for greenhouse irrigation |
| 27 | [Point-in-time features and training splits](week-27.md) | Bakery stockout training dataset |
| 28 | [Tracked model, drift, and deployment gate](week-28.md) | Parcel-delay model release monitor |
| 29 | [Backfill, reconcile, and publish a correction](week-29.md) | Ticket settlement for a regional cinema chain |
| 30 | [Durable click replay and event-time windows](week-30.md) | Museum gallery entry feed |
| 31 | [Incident rollback, recovery, and access checks](week-31.md) | Service incident console for an appliance repair network |
| 32 | [Reproduce a retail portfolio release](week-32.md) | Reproducible release for a neighborhood snow-clearance tracker |
