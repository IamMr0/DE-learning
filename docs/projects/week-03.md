# Study week 2 · Lab 3 · SQL query construction

Complete the [Week 2 production exercise](../production-exercises.md#week-2) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/01-foundations.md#week-3-sql-query-construction) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w03.py) seeds customers, orders, lines, and a calendar in SQLite, runs the [course SQL](../../project/sql/queries.sql), and projects daily results to the studio. It compares the joined line count with distinct completed orders. The outer join retains the customer with no orders, and the calendar window reconciles to total sales.

From the repository root, publish the report.

```text
python -m project.weeks --week 3 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/3) with [its API](http://localhost:3000/api/weeks/3). Next.js reads the same published `week-03.json` snapshot for both routes.

Jan 1 has two joined lines, one completed order, and 3,000 cents in sales. Jan 2 has three joined lines, two completed orders, and 3,250 cents in sales. Average order value is 3,000 and 1,625 cents respectively. The wrong-grain count is the failure example. The distinct count produces the report's recovered order counts.

### Deployment check

Verify the API returns the dates in order and the screen shows the distinct order counts beside the joined counts. Restart the web process and verify that the published values persist. Run the course SQL against PostgreSQL if you need service-backed evidence.

## Independent project · Ferry route occupancy

Build a dispatch view of boarded passengers and bookings by route and service day. A booking can contain several passenger groups, and dispatch needs to distinguish booking volume from passenger volume.

### Source fixture

Seed `routes`, `service_days`, `bookings`, and `booking_groups`. On a single service day, route Harbor has boarded bookings B1 with group sizes 2 and 1 and B2 with group size 4. Add cancelled B3 with group size 5. Give route Island a scheduled service day with zero bookings. Include booking status and an explicit UTC service date.

### Product to build

Load the fixture into SQLite or the course PostgreSQL service. Write a grouped query at route-day grain that counts boarded bookings and sums boarded passenger groups. Preserve empty route-days with a left join to the schedule. Persist the relations and SQL view, expose a bounded date-filtered API, and render bookings and passengers together.

### Acceptance and operations

Harbor returns two boarded bookings and seven passengers. Island returns zero for both metrics. Add a second group of three to B2 and confirm the screen shows ten passengers and two bookings. Demonstrate that a naive join count overstates bookings. Confirm an empty date range returns an empty series and include the query plan and reseed command in the release notes.

Spend 2 hours tracing joins in the worked slice, 5 hours building and serving the ferry query, and 2 hours testing grain and release.
