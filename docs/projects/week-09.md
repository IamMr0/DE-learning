# Study week 6 · Supporting lab 9 · Files, object storage, and query plans

Use the worked example for the [Week 6 production exercise](../production-exercises.md#week-6). The independent build below is additional practice.

[Course lesson](../course/07-storage.md#week-9-files-object-storage-and-query-plans) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w09.py) expands the validated click fixture into equivalent CSV and date-partitioned JSON Lines datasets. A local manifest simulates object keys and lists the row count and digest of each partition. The reader compares a filtered full scan with the selected partition.

From the repository root, publish the report.

```text
python -m project.weeks --week 9 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/9) with [its API](http://localhost:3000/api/weeks/9). Next.js reads the same published `week-09.json` snapshot for both routes.

Both paths return 3,000 views per product for Jan 1. The CSV reader consumes 12,000 data rows and the partitioned reader consumes 6,000. The portable JSON Lines partition can read more bytes than the entire compact CSV, so use both rows and bytes to interpret the result. Corrupting the selected file triggers a simulated checksum incident. Restoring it recovers the same counts.

### Deployment check

Confirm both result columns appear in the API and screen. Compare the data-file and byte metrics with the course DuckDB and Parquet query plans for a projection and pruning comparison. Use a read-only data directory for the serving process.

## Independent project · Wind farm telemetry explorer

Build a date-filtered daily generation view for a maintenance analyst and show what one date selection actually reads.

### Source fixture

Seed readings with `reading_id,turbine_id,observed_at,energy_wh` for two UTC days. On Jan 1 set W1 to 120 and 180 Wh across two readings and W2 to 200 Wh. On Jan 2 set W1 to 220 Wh and W2 to 250. Add a fixture revision with nullable `firmware` only on the second day.

### Product to build

Write a CSV baseline and Parquet partitions by UTC day using the lesson's tooling. Persist a manifest with counts, schema version and checksums. Run equivalent DuckDB queries against both formats and expose API rows by date plus the data files touched. Build a date picker that shows generation totals and a clear unavailable state for an unreadable partition.

### Acceptance and operations

Jan 1 returns W1 at 300 Wh and W2 at 200 Wh on both paths. Verify the Parquet plan prunes the Jan 2 partition and the reader can scan both schema versions with absent firmware treated as null. Corrupt the Jan 1 partition, serve a clear error for that selection, verify Jan 2 still returns 220 and 250 Wh, and restore Jan 1. Record byte counts and the publication and restore commands.

Spend 2 hours on format and manifest experiments, 5 hours on the DuckDB query and screen, and 2 hours on schema compatibility and recovery.
