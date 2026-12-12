# Study week 4 · Lab 8 · dbt and incremental transformations

Complete the [Week 4 production exercise](../production-exercises.md#week-4) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/07-storage.md#week-8-dbt-and-incremental-transformations) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w08.py) uses SQLite to simulate the [dbt model graph](../../project/transform/dbt_project.yml). A staging view joins order headers and items, a line-keyed model stores the incremental result, and a daily query serves aggregates. The job tests the corrected model against both a full refresh and a source totals query.

From the repository root, publish the report.

```text
python -m project.weeks --week 8 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/8) with [its API](http://localhost:3000/api/weeks/8). Next.js reads the same published `week-08.json` snapshot for both routes.

The simulated correction changes the O4 line 2 unit price from 500 to 600 cents. A Jan 3 replay misses it and leaves Jan 2 at 3,250 cents. Replaying Jan 2 produces 3,350 cents, matching a full refresh. Jan 1 stays at 3,000 cents.

### Deployment check

Publish the report and check all four result columns through the API and page. Re-run from a clean output directory before comparing with a service-backed `dbt build` from the course lesson. Keep credentials for the materialization job separate from the read-only serving credential.

## Independent project · Support response-time mart

Build a dbt mart for a team lead who needs resolved ticket counts and average first-response minutes by intake day and queue.

### Source fixture

Seed ticket and response relations. Set T1 in queue Blue on Jan 1 to a 10-minute first response. For Jan 2 Blue, use T2 with 20 minutes and T3 with 40. Add a second later response to T2 and an unresolved ticket. In a second fixture revision change T3's first response to 30 minutes.

### Product to build

Declare fixtures as dbt sources in PostgreSQL, create staging models with consistent timestamps, use a ticket-keyed incremental fact, and compute daily counts and averages in a mart. Require unique and non-null ticket keys and reconcile against a source query. Serve the dbt output with a date and queue filter plus a freshness field.

### Acceptance and operations

Jan 1 Blue starts at one resolved ticket and 10 minutes. Jan 2 Blue starts at two resolved tickets and 30 minutes. Run with a window that misses Jan 2 and show the old result. Replay Jan 2 and verify two tickets and 25 minutes, with identical results after a full refresh. Document how an operator selects the replay date and how a source hard deletion would be handled.

Spend 2 hours on the model graph, 5 hours building and serving the mart, and 2 hours on the correction, tests, and deployment.
