# Week 4 Relational Databases and Reliability

[Worked lesson](../docs/course/01-foundations.md#week-4-transactions-indexes-and-database-design) · [Learning plan](../docs/learning-plan.md) · [Week 3](../week3/README.md) · [Week 5](../week5/README.md)

**Learn.** Design a relational schema with primary and foreign keys, uniqueness, and normalization through third normal form. Learn ACID transactions, isolation levels, locks, deadlocks, MVCC, indexes, query planning, and backup and restore. Compare OLTP and OLAP, row and column storage, vertical and horizontal scaling, replication and sharding, and availability and consistency during network partitions under CAP. Compare PostgreSQL, MySQL, MariaDB, Amazon Aurora, Oracle Database, and Microsoft SQL Server for operational workloads.

**Lab.**

1. Normalize a flat retail extract into customers, products, orders, and order items. Draw an entity relationship diagram and enforce the important constraints.
2. Measure a representative filter with `EXPLAIN (ANALYZE, BUFFERS)` on a seeded dataset large enough to expose plan differences. Add an appropriate index, refresh statistics as needed, and explain the plan even if the optimizer still selects a scan.
3. Open two database connections to observe row locking and transaction visibility. Roll back a multi-table write. Dump the database and restore it into a separate local database.

**Save.** Add `week4/schema.sql`, an ER diagram, and notes with index plans, concurrency observations, and restore commands.

**Check.**

- [ ] Invalid references and duplicate business keys fail the intended constraints.
- [ ] A failed transaction leaves the order and line tables consistent.
- [ ] The restored database matches source row counts and a known sales total.

**Read.** [PostgreSQL documentation](https://www.postgresql.org/docs/current/index.html)
