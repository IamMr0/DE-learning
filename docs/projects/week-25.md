# Study week 9 · Lab 25 · Sales metrics by day and category

Complete the [Week 9 production exercise](../production-exercises.md#week-9) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Weekly project guide](README.md) · [Course lesson](../course/25-serving.md#week-25-analytics-and-business-intelligence) · [Worked pipeline](../../project/weeks/w25.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 25 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/25` and compare the result table with `GET /api/weeks/25` and `.lab/studio/week-25.json`. Check that the API returns week 25 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The retail job loads the fixtures, builds `dim_product`, and queries completed orders and gross cents by UTC day and category. The sum of category cents reconciles against day-level sales from raw input. January 2 has 3,250 cents overall, split into 1,250 Electronics and 2,000 Stationery. That day has two unique completed orders across all categories, while the two category counts are one and two.

The unknown-category probe returns an empty result. Selecting Stationery for the same date returns 2,000 cents. The job also renders a local HTML sales view in its working directory.

## Independent project

### Bike-share fee dashboard

A bike-share analyst needs to compare fees by station without inflating the count of rides. Generate a synthetic fee CSV with `ride_id,fee_line_id,completed_at_utc,start_station,fee_type,amount_cents,status`. Include a 300-cent base charge and 100-cent accessory on one completed ride, a 250-cent base charge on another, and a cancelled ride on the same day.

- Load a line-grain fact and a station dimension into SQLite. Compute revenue and distinct completed rides by UTC day. Support breakdowns by station and fee type within a bounded date range through a read-only API.
- Build a screen showing total fees, unique rides, and category breakdown with date and station filters. Label the units and render a usable empty state. Document how to interpret overlapping fee types.
- Verify 650 cents and two completed rides, with two distinct rides in base charges and one in accessories. Inject a missing station mapping and exercise your documented row-retention policy. Restore the mapping and verify that the total reconciles.
- Deploy the writer and UI separately. Smoke-test an API filter and confirm the screen matches published numbers. Compare source and serving freshness after a delayed import.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
