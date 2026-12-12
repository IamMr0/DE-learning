# Study week 4 · Supporting lab 7 · Dimensional modeling and slowly changing dimensions

Use the worked example for the [Week 4 production exercise](../production-exercises.md#week-4). The independent build below is additional practice.

[Course lesson](../course/07-storage.md#week-7-dimensional-modeling-and-slowly-changing-dimensions) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w07.py) loads the two order partitions and uses the [warehouse builder](../../project/warehouse.py) to resolve each line to the customer's city at its order time. The fact table stores a surrogate key into a Type 2 dimension.

From the repository root, publish the report.

```text
python -m project.weeks --week 7 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/7) with [its API](http://localhost:3000/api/weeks/7). Next.js reads the same published `week-07.json` snapshot for both routes.

Jan 1 Bangkok has 3,000 cents. On Jan 2, Chiang Mai has 1,500 and Phuket has 1,750. A simulated timestamp earlier than customer history fails the join-count check and rolls back the rebuild. Restoring the source timestamp reproduces the same city totals.

### Deployment check

Verify the page identifies the city as of the order time and preserves the two C1 cities across dates. Compare the day's city sums with Week 6. Rebuild the report and confirm the values remain stable. The worked builder reconstructs keys from a full fixture snapshot.

## Independent project · School bus depot performance

Give a transit planning team historical delay minutes by depot even when buses move between depots.

### Source fixture

Seed `bus_history` with B17 assigned to East from Jan 1 00:00 UTC and West from Jan 2 00:00 UTC. Seed trips T1 for B17 on Jan 1 with four delay minutes and T2 exactly on the reassignment boundary with six. Add T3 arriving late for Jan 1 with three minutes, and a separate T4 before the first assignment.

### Product to build

Store a trip-grain fact in SQLite with a surrogate key for the historical bus version, plus a date dimension and a depot attribute. Resolve facts with half-open validity intervals and keep published surrogate keys stable across retries. Expose depot-day delay totals through an API and a simple screen. Keep unresolved trips in a separate pending store with reason codes.

### Acceptance and operations

T1 belongs to East and T2 to West. After replaying T3, Jan 1 East has seven delay minutes and Jan 2 West has six. T4 remains pending while the dashboard totals stay intact. Supply an older assignment interval, replay T4, and confirm there is exactly one fact for it. Test for overlapping intervals and document how fact and dimension loads are ordered.

Spend 2 hours on grain and boundary tests, 5 hours on the star schema and view, and 2 hours on late-arrival recovery and release.
