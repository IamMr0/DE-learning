# Study week 3 · Lab 6 · Repeatable batch ETL

Complete the [Week 3 production exercise](../production-exercises.md#week-3) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/01-foundations.md#week-6-repeatable-batch-etl) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w06.py) uses the [batch pipeline](../../project/batch.py) to extract hashed date partitions, validate raw rows, replace each day in a SQLite transaction, and independently reconcile sales from raw input.

From the repository root, publish the report.

```text
python -m project.weeks --week 6 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/6) with [its API](http://localhost:3000/api/weeks/6). Next.js reads the same published `week-06.json` snapshot for both routes.

Jan 1 has three accepted rows, one duplicate, and 3,000 cents. Jan 2 has three accepted rows, one reject, and 3,250 cents. Each begins with four raw rows. The job replays Jan 1, injects a Jan 2 pre-commit failure, checks the last-good totals and rejects, and retries Jan 2. One failed attempt in the ledger is expected.

### Deployment check

Run twice from separate job invocations and confirm the report still shows both days. Compare the report's raw and classified counts and check that the page can load after the jobs exit. Use the lesson's named workspace to inspect the run ledger and raw manifests outside the studio's temporary workspace.

## Independent project · Water utility meter imports

Build a daily flow report that helps a utility operator verify zone totals and review incomplete imports.

### Source fixture

Define a daily CSV with `date,meter_id,zone,liters`. Seed Jan 1 with N1 North 60 and N2 North 40, plus a duplicate N1 row. Seed Jan 2 with N1 North 70, N2 North 30, and an invalid South meter row with negative liters. Add a corrected Jan 2 file that sets N1 to 80 and removes N2.

### Product to build

Extract by date to content-addressed raw files and a manifest. Validate nonnegative integer liters and unique meter-day records, separating duplicates and rejects. Replace each complete date in one SQLite transaction, with an attempt ledger. Publish an API for date and zone totals and a screen showing row accounting and last successful import.

### Acceptance and operations

Verify North starts at 100 liters on both days. Jan 1 produces one duplicate and Jan 2 one reject. Inject a failure before committing the corrected Jan 2 partition and show both totals remain 100. Retry and confirm Jan 2 becomes 80, Jan 1 stays 100, and a second retry leaves totals stable. Document the correction and reconciliation commands.

Spend 2 hours on replacement semantics, 5 hours on the importer and operator screen, and 2 hours on reconciliation, replay, and release.
