# Week 5 Data Sources and Extraction

[Worked lesson](../docs/course/01-foundations.md#week-5-source-contracts-http-and-snapshots) · [Learning plan](../docs/learning-plan.md) · [Week 4](../week4/README.md) · [Week 6](../week6/README.md)

**Learn.** Compare operational databases, APIs, application logs, mobile apps, and IoT sensors by collection method, schema, frequency, time semantics, and reliability. Define expected volume, freshness, ownership, retention, and handling for sensitive fields. Learn full and incremental extracts, API pagination, rate limits, timeouts, retries with backoff, checkpoints, event versus ingestion time, CSV, JSON Lines, and basic schema evolution. Compare batch, streaming, hybrid, and real-time requirements.

**Lab.**

1. Extract a complete product catalog from a deterministic paged HTTP fixture. Also export an orders snapshot from PostgreSQL. Store raw outputs in source and date partitions with metadata for source, run ID, extraction time, row count, and checksum.
2. Simulate a transient API failure and a rate-limit response in the fixture. Set bounded retry behavior and make a terminal failure visible to the caller.
3. Add an incremental database extract. Order by `(updated_at, stable_id)` with a safe upper boundary, then persist its checkpoint only after the output is durable. Document how a transaction that becomes visible late can require an overlap window with deduplication or change data capture.

**Save.** Add extractors, fixtures, one sample manifest, and `week5/source-contracts.md` describing keys, schema, update behavior, lateness, and recovery.

**Check.**

- [ ] All expected pages appear once, and two records with the same update timestamp are extracted.
- [ ] The raw output checksum and count match its manifest.
- [ ] An interrupted extract preserves the previous checkpoint and a retry produces the expected records.

**Read.** [Python HTTP modules](https://docs.python.org/3/library/internet.html) · [PostgreSQL data export](https://www.postgresql.org/docs/current/sql-copy.html)
