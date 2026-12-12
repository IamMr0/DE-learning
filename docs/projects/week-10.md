# Study week 4 · Supporting lab 10 · Warehouse and lakehouse design

Use the worked example for the [Week 4 production exercise](../production-exercises.md#week-4). The independent build below is additional practice.

[Course lesson](../course/07-storage.md#week-10-warehouses-lakes-table-formats-and-ownership) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w10.py) publishes retail aggregates into content-addressed local objects and version manifests. An atomic current pointer acts as a commit boundary. This is a single-writer simulation of versioned tables. The lesson compares it with a local Delta table and its transaction log.

From the repository root, publish the report.

```text
python -m project.weeks --week 10 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/10) with [its API](http://localhost:3000/api/weeks/10). Next.js reads the same published `week-10.json` snapshot for both routes.

Version 0 contains one day and 3,000 cents. A simulated interruption after staging the second day leaves version 0 current and version 1 unreadable. Retrying the same content address commits version 1 with two days and 6,250 cents. A historical read of version 0 still yields one day and 3,000 cents.

### Deployment check

Read the API and page after publication and confirm the historical and current versions are identified correctly. Re-run from a clean directory without reusing the working versions. Record who may publish the pointer and who may read it, then compare commit and retention behavior with the course Delta exercise.

## Independent project · City tree survey revisions

Build a versioned coverage report for a parks analyst comparing today's street-tree canopy totals with the published version used in last month's report.

### Source fixture

Seed a synthetic survey export with `tree_id,district,survey_month,canopy_m2`. Version 0 includes A1 in North with 12 and B1 in South with 20 square meters. The next revision sets A1 to 15 and adds A2 in North with 5. Keep B1 unchanged and identify the survey team as the publisher.

### Product to build

Persist a versioned table using the course Delta tooling. Validate unique tree-month keys and nonnegative canopy values before commit. Expose a district summary API with optional version selection and show the selected version and canopy totals in the UI. Record the owner, schema, and a retention period long enough to keep the baseline revision.

### Acceptance and operations

Verify version 0 returns North 12 and South 20. Reject a malformed revision before commit and confirm current still points to version 0. Publish the corrected revision once, giving version 1 with North 20 and South 20. Check the pinned version 0 endpoint again and verify reprocessing the same source digest produces no additional version. Document the version recovery procedure and a comparison with a warehouse-only approach.

Spend 2 hours on table versioning and retention, 5 hours on validation and serving snapshots, and 2 hours on interruption and time-travel checks.
