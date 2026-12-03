# Week 3 SQL for Data Engineering

[Worked lesson](../docs/course/01-foundations.md#week-3-sql-query-construction) · [Learning plan](../docs/learning-plan.md) · [Week 2](../week2/README.md) · [Week 4](../week4/README.md)

**Learn.** Practice DDL, DML, keys, constraints, filtering, sorting, NULL and three-valued logic, aggregation, joins, set operations, subqueries, CTEs, and window functions. Work with dates, time zones, fixed-precision numeric types, views, and query parameters. Identify table grain before every join and predict fan-out.

**Lab.**

1. Run local PostgreSQL and load customers, orders, and order items. Include a customer without orders, an order with multiple lines, and orders in multiple statuses.
2. Write queries for per-day gross sales, completed orders, orders per customer including zero, latest order per customer with a deterministic tie-breaker, and a seven-day running calculation using a date spine.
3. Compare `COUNT(*)`, `COUNT(column)`, and `COUNT(DISTINCT order_id)` after joining order lines. Write a query that flags unexpected duplicates or unmatched references.

**Save.** Add schema, seed, and query files under `week3/sql/`, with expected output for a small fixture.

**Check.**

- [ ] A fresh database can load the seed and produce the documented results.
- [ ] Gross sales and completed-order counts reconcile even when order rows join to multiple lines.
- [ ] You can explain which filters belong before or after aggregation and why a left join can lose rows.

**Read.** [PostgreSQL tutorial](https://www.postgresql.org/docs/current/tutorial.html) · [SQL roadmap](https://roadmap.sh/sql)
