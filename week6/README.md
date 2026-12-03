# Week 6 Batch ETL

[Worked lesson](../docs/course/01-foundations.md#week-6-repeatable-batch-etl) · [Learning plan](../docs/learning-plan.md) · [Week 5](../week5/README.md) · [Week 7](../docs/07-12-storage-and-modeling.md#week-7-dimensional-modeling-and-warehousing)

**Learn.** Separate extract, transform, and load boundaries. Compare ETL and ELT. Practice schema validation, type conversion, standardization, deduplication, transactional staging, upserts, date parameters, and backfills. Define idempotency as producing the same target state when replaying the same input. Learn Docker image, container, volume, port, health check, environment variable, and Compose service basics.

**Lab.**

1. Build a Python job that reads raw fixtures for a supplied logical date, validates rows, writes rejects with reasons, and loads PostgreSQL staging tables. Publish valid rows in a transaction and calculate the daily sales summary with SQL.
2. Make the load repeatable for the same logical date. Introduce an invalid price, a duplicate business key, and a simulated interruption before commit. Run the original date again and backfill a second date.
3. Document startup, reset, load, and verification commands. Use Docker Compose for local PostgreSQL and record the application and database versions.

**Save.** Add `week6/pipeline/`, `week6/tests/`, a Compose file, and a run note with sample input counts, target counts, and sales totals.

**Check.**

- [ ] Running the same input twice leaves target counts and totals identical.
- [ ] Valid, rejected, and duplicate counts reconcile to the raw rows with mutually exclusive categories.
- [ ] A failed publish preserves the previous valid state, and a targeted backfill leaves other dates intact.
- [ ] A new checkout can reproduce the fixture results using the recorded setup and commands.

**Read.** [Docker Compose](https://docs.docker.com/compose/) · [PostgreSQL INSERT](https://www.postgresql.org/docs/current/sql-insert.html)
