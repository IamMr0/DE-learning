# Foundation assignments for Weeks 1 to 6

Use these labs alongside the [weekly project pairs](projects/README.md). Save your own work under `learner/week-NN/` at the repository root.

## Week 1 Data Engineering and the Development Environment

[Worked lesson](course/01-foundations.md#week-1-the-role-and-development-tools) · [Project pair](projects/week-01.md)

**Learn.** Explain how a data engineer, data analyst, and data scientist contribute to a product. Trace generation, storage, ingestion, transformation, and serving. Choose a tool based on throughput, freshness, cost, failure recovery, and the team's operating capacity. Learn Git clone, branch, diff, stage, commit, merge, and conflict resolution. Practice Linux paths, files, permissions, environment variables, pipes, redirects, processes, logs, and exit codes. Learn how hostnames, DNS, IP addresses, ports, TCP, HTTP, and TLS fit together.

**Lab.**

1. Use PowerShell for Windows setup and a Linux shell for the Linux exercises. On Windows, use WSL if available. Record the shell, Git, and Python versions and create a Python virtual environment.
2. Create a three-row `events.csv` fixture with columns `event_id` and `event_type`. Use a shell pipeline to count rows and filter for one event type. Redirect output, inspect an exit status, and run a harmless foreground process that you can identify and stop.
3. From a directory containing only the fixture, run `python -m http.server --bind 127.0.0.1 8000`. In another shell, request `http://127.0.0.1:8000/events.csv` with `curl -i` or `curl.exe -i` on Windows. Record the HTTP status, then request a missing file and repeat the original request after stopping the server. Explain how a connection failure differs from an HTTP error response.
4. Use a practice branch to commit the exercise notes and inspect the diff. Draw the retail data flow and identify who owns a bad source record, a broken job, and a misleading chart.

**Save.** Add `learner/week-01/setup.md` with reproducible setup commands and `learner/week-01/lifecycle.md` with the source-to-consumer diagram, role responsibilities, and tool-selection constraints.

**Check.**

- [ ] A new shell can reproduce the fixture request and row count from your notes.
- [ ] You can explain the failure at the network or application layer using the observed output.
- [ ] Your diagram traces one order from creation to a sales metric and identifies who owns each handoff.

**Read.** [Pro Git](https://git-scm.com/book/en/v2) · [WSL documentation](https://learn.microsoft.com/windows/wsl/)

## Week 2 Python and Data Structures

[Worked lesson](course/01-foundations.md#week-2-python-collections-and-tabular-data) · [Project pair](projects/week-02.md)

**Learn.** Practice types, functions, modules, collections, exceptions, context managers, iterators, generators, type hints, logging, virtual environments, and dependency management. Read and write CSV and JSON Lines. Parse UTC timestamps and use `Decimal` for money. Profile tabular data with pandas by inspecting types and nulls, filtering, grouping, and joining. Compare lists, tuples, dictionaries, sets, stacks, queues, and trees at the level needed to choose a structure. Explain search, sorting, hashing, time and space complexity, and the memory cost of holding each distinct key. Compare Python, Java, Scala, and Go by ecosystem, interoperability, and runtime characteristics.

**Lab.**

1. Create a command-line parser for a seeded click-event fixture. Yield validated records from a file, write malformed records with reasons to a reject file, and produce deterministic counts by event type.
2. Deduplicate by event ID with a set. Compare the cost and measured behavior of set membership and a list scan at two input sizes. Explain the memory limit of keeping all IDs.
3. Add tests for a missing key, invalid timestamp, duplicate event, empty file, and valid record. Log counts without logging full rejected payloads.
4. Load the accepted events into pandas, inspect types and null counts, join to a small product lookup, and reproduce the parser's counts by event type. Record how the join handles a missing lookup.

**Save.** Add `learner/week-02/parse_events.py`, tests, small fixtures, and `learner/week-02/notes.md` with the comparison and run commands.

**Check.**

- [ ] The same fixture yields identical counts on two runs, and raw count equals accepted unique, rejected, and duplicate counts combined.
- [ ] A malformed record goes to the reject file while valid records continue processing.
- [ ] Unit tests pass and you can explain how the deduplication structure scales.
- [ ] The pandas summary matches the parser and accounts for unmatched lookup rows.

**Read.** [Python tutorial](https://docs.python.org/3/tutorial/) · [pandas tutorials](https://pandas.pydata.org/docs/getting_started/intro_tutorials/) · [Python for Data Analysis roadmap](https://roadmap.sh/python-data-analysis)

## Week 3 SQL for Data Engineering

[Worked lesson](course/01-foundations.md#week-3-sql-query-construction) · [Project pair](projects/week-03.md)

**Learn.** Practice DDL, DML, keys, constraints, filtering, sorting, NULL and three-valued logic, aggregation, joins, set operations, subqueries, CTEs, and window functions. Work with dates, time zones, fixed-precision numeric types, views, and query parameters. Identify table grain before every join and predict fan-out.

**Lab.**

1. Run local PostgreSQL and load customers, orders, and order items. Include a customer without orders, an order with multiple lines, and orders in multiple statuses.
2. Write queries for per-day gross sales, completed orders, orders per customer including zero, latest order per customer with a deterministic tie-breaker, and a seven-day running calculation using a date spine.
3. Compare `COUNT(*)`, `COUNT(column)`, and `COUNT(DISTINCT order_id)` after joining order lines. Write a query that flags unexpected duplicates or unmatched references.

**Save.** Add schema, seed, and query files under `learner/week-03/sql/`, with expected output for a small fixture.

**Check.**

- [ ] A fresh database can load the seed and produce the documented results.
- [ ] Gross sales and completed-order counts reconcile even when order rows join to multiple lines.
- [ ] You can explain which filters belong before or after aggregation and why a left join can lose rows.

**Read.** [PostgreSQL tutorial](https://www.postgresql.org/docs/current/tutorial.html) · [SQL roadmap](https://roadmap.sh/sql)

## Week 4 Relational Databases and Reliability

[Worked lesson](course/01-foundations.md#week-4-transactions-indexes-and-database-design) · [Project pair](projects/week-04.md)

**Learn.** Design a relational schema with primary and foreign keys, uniqueness, and normalization through third normal form. Learn ACID transactions, isolation levels, locks, deadlocks, MVCC, indexes, query planning, and backup and restore. Compare OLTP and OLAP, row and column storage, vertical and horizontal scaling, replication and sharding, and availability and consistency during network partitions under CAP. Compare PostgreSQL, MySQL, MariaDB, Amazon Aurora, Oracle Database, and Microsoft SQL Server for operational workloads.

**Lab.**

1. Normalize a flat retail extract into customers, products, orders, and order items. Draw an entity relationship diagram and enforce the important constraints.
2. Measure a representative filter with `EXPLAIN (ANALYZE, BUFFERS)` on a seeded dataset large enough to expose plan differences. Add an appropriate index, refresh statistics as needed, and explain the plan even if the optimizer still selects a scan.
3. Open two database connections to observe row locking and transaction visibility. Roll back a multi-table write. Dump the database and restore it into a separate local database.

**Save.** Add `learner/week-04/schema.sql`, an ER diagram, and notes with index plans, concurrency observations, and restore commands.

**Check.**

- [ ] Invalid references and duplicate business keys fail the intended constraints.
- [ ] A failed transaction leaves the order and line tables consistent.
- [ ] The restored database matches source row counts and a known sales total.

**Read.** [PostgreSQL documentation](https://www.postgresql.org/docs/current/index.html)

## Week 5 Data Sources and Extraction

[Worked lesson](course/01-foundations.md#week-5-source-contracts-http-and-snapshots) · [Project pair](projects/week-05.md)

**Learn.** Compare operational databases, APIs, application logs, mobile apps, and IoT sensors by collection method, schema, frequency, time semantics, and reliability. Define expected volume, freshness, ownership, retention, and handling for sensitive fields. Learn full and incremental extracts, API pagination, rate limits, timeouts, retries with backoff, checkpoints, event versus ingestion time, CSV, JSON Lines, and basic schema evolution. Compare batch, streaming, hybrid, and real-time requirements.

**Lab.**

1. Extract a complete product catalog from a deterministic paged HTTP fixture. Also export an orders snapshot from PostgreSQL. Store raw outputs in source and date partitions with metadata for source, run ID, extraction time, row count, and checksum.
2. Simulate a transient API failure and a rate-limit response in the fixture. Set bounded retry behavior and make a terminal failure visible to the caller.
3. Add an incremental database extract. Order by `(updated_at, stable_id)` with a safe upper boundary, then persist its checkpoint only after the output is durable. Document how a transaction that becomes visible late can require an overlap window with deduplication or change data capture.

**Save.** Add extractors, fixtures, one sample manifest, and `learner/week-05/source-contracts.md` describing keys, schema, update behavior, lateness, and recovery.

**Check.**

- [ ] All expected pages appear once, and two records with the same update timestamp are extracted.
- [ ] The raw output checksum and count match its manifest.
- [ ] An interrupted extract preserves the previous checkpoint and a retry produces the expected records.

**Read.** [Python HTTP modules](https://docs.python.org/3/library/internet.html) · [PostgreSQL data export](https://www.postgresql.org/docs/current/sql-copy.html)

## Week 6 Batch ETL

[Worked lesson](course/01-foundations.md#week-6-repeatable-batch-etl) · [Project pair](projects/week-06.md)

**Learn.** Separate extract, transform, and load boundaries. Compare ETL and ELT. Practice schema validation, type conversion, standardization, deduplication, transactional staging, upserts, date parameters, and backfills. Define idempotency as producing the same target state when replaying the same input. Learn Docker image, container, volume, port, health check, environment variable, and Compose service basics.

**Lab.**

1. Build a Python job that reads raw fixtures for a supplied logical date, validates rows, writes rejects with reasons, and loads PostgreSQL staging tables. Publish valid rows in a transaction and calculate the daily sales summary with SQL.
2. Make the load repeatable for the same logical date. Introduce an invalid price, a duplicate business key, and a simulated interruption before commit. Run the original date again and backfill a second date.
3. Document startup, reset, load, and verification commands. Use Docker Compose for local PostgreSQL and record the application and database versions.

**Save.** Add `learner/week-06/pipeline/`, `learner/week-06/tests/`, a Compose file, and a run note with sample input counts, target counts, and sales totals.

**Check.**

- [ ] Running the same input twice leaves target counts and totals identical.
- [ ] Valid, rejected, and duplicate counts reconcile to the raw rows with mutually exclusive categories.
- [ ] A failed publish preserves the previous valid state, and a targeted backfill leaves other dates intact.
- [ ] A new checkout can reproduce the fixture results using the recorded setup and commands.

**Read.** [Docker Compose](https://docs.docker.com/compose/) · [PostgreSQL INSERT](https://www.postgresql.org/docs/current/sql-insert.html)
