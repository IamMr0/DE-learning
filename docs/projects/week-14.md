# Study week 6 · Supporting lab 14 · MapReduce and skew

Use the worked example for the [Week 6 production exercise](../production-exercises.md#week-6). The independent build below is additional practice.

[Course lesson](../course/13-processing.md#week-14-clusters-hadoop-and-mapreduce)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 14 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w14.py). Four synthetic keys give a partition load of 3, 3, 3, 3 for the balanced input. On the hot input, one mapper leaves a partial attempt file. A retry commits its full map output under the task ID. The reducer reads committed files, sums 12 records, and produces partition counts of 1, 9, 1, 1. The result is checked against a direct counter and the existing MapReduce simulation.

To exercise Hadoop Streaming, run the lesson's mapper, sort and reducer example and verify P1 is counted twice. In a cluster diagram, place the committed and temporary artifacts, identify who retries a mapper, and identify which data crosses the shuffle.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/14` and open `/weeks/14`. Verify that the API returns `week: 14` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Parcel scan sort-center workload

A parcel hub wants to see which reducer would be overloaded by scans from its busiest sorting belt. Generate two local input files with 100 rows each and columns `scan_id,sort_center,belt_id,scanned_at`. Use ten distinct belt IDs. In the balanced fixture each belt appears ten times. In the skewed fixture one belt appears 73 times and the other nine appear three times each.

Run four logical mappers and four reducers. Emit count pairs by belt, use a stable hash and persist map attempts and reducer counts. Commit by task identity and show a comparison of partition loads and per-belt counts from SQLite or a persisted reducer manifest. Expose `GET /api/belt-load?fixture=skewed` and a dashboard with both distributions and the hottest partition.

### Acceptance and operations

- Both runs publish 100 input records, with a 73-record hot belt in the skewed run. Confirm every reduction with an independent counter and document any balanced-key hash collisions.
- Force a mapper interruption after some pairs are staged and run a duplicate attempt for the same task. Publish one complete result per task and match the fault-free totals. Log the task and attempt IDs.
- Start the serving process from committed outputs only. Verify that the page still shows the previous complete run while staging is incomplete. Document who can remove expired attempt artifacts and how the serving process discovers the active result.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
