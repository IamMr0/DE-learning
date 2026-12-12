# Study week 6 · Lab 15 · Distributed joins and Spark plans

Complete the [Week 6 production exercise](../production-exercises.md#week-6) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/13-processing.md#week-15-spark-execution-plans)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 15 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w15.py). A local plan simulation compares repartitioning click facts by product with replicating a two-row dimension to four logical workers. The missing P2 lookup first fails explicitly. With P2 recovered, the 1,600-row run moves 1,300 fact rows and the 16,000-row run moves 13,000. The broadcast creates eight dimension rows across worker copies in the model. The two strategies agree with SQLite and the large run produces 13,000 Electronics plus 3,000 Stationery views.

Run the lesson's PySpark job to inspect engine plans. Verify the operator changes across the two joins and compare the 1,000-repeat result to the studio page. The modeled movement counts are logical records.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/15` and open `/weeks/15`. Verify that the API returns `week: 15` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Bike-share station usage

A mobility team needs station-zone trip counts before choosing a join strategy. Write a station CSV with `station_id,zone` for A and B in central and C in outer. Generate trip Parquet with `trip_id,station_id,started_at` at sizes 10,000 and 100,000. Repeat a pattern of eight A, one B and one C. Create a bad dimension snapshot missing C.

Use a PySpark shuffle join and broadcast join. Check unknown fact keys before publication and reconcile both results to a SQL reference. Persist published aggregates and plan/operator metadata in SQLite or Parquet. Expose `GET /api/trip-usage?size=100000` and a page with zone counts, input size, observed elapsed time, and output file counts.

### Acceptance and operations

- At 10,000 rows expect 9,000 central and 1,000 outer. At 100,000 expect 90,000 and 10,000. Compare the engine plans and count output files for two partition settings.
- Run with the missing station. Refuse to replace the visible snapshot, report the orphan count, and confirm the recovered snapshot after restoring C.
- Start the serving process with access to the published path and smoketest both sizes. Document the Spark and Java versions, input paths, broadcast dimension size, and the procedure to rerun after a catalog correction.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
