# Study week 4 · Supporting lab 11 · NoSQL access patterns

Use the worked example for the [Week 4 production exercise](../production-exercises.md#week-4). The independent build below is additional practice.

[Course lesson](../course/07-storage.md#week-11-nosql-and-access-patterns)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 11 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w11.py). It loads the synthetic catalog into SQLite, then uses an in-memory cache keyed by product ID with a five-second TTL. The test clock advances without sleeping. A source write changes P1 to revision 2. At second 4 the cache still returns revision 1. At second 5 the cache misses and reloads revision 2. Replacing the cache process also returns revision 2 from SQLite. The API and page should display the four probes in that order.

For the Redis version, run the lesson's `SET`, `GET`, `TTL`, and `DEL` sequence. Confirm that a deleted or expired key misses and that the application still has a reachable source for fallback.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/11` and open `/weeks/11`. Verify that the API returns `week: 11` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Library pickup desk

The circulation desk needs a fast lookup of a branch's pickup hours and a way to confirm a last-minute closure reached the public page. Work from a local CSV with columns `branch_id,name,pickup_closes_at,revision`. Use `north,North,18:00,1` and `west,West,17:00,1`. Supply a correction CSV with `north,North,15:00,2` and a subsequent stale revision-1 correction for north.

Load revisions into SQLite and read through a cache keyed by branch ID. Choose an invalidation or versioned-write policy and use a fake clock in tests. Implement `GET /api/pickup/north` with hours, revision and freshness status, plus a desk page with a branch picker and a fallback/error state. Write a one-paragraph decision comparing the cache and a document or wide-column store for branch lookups and explaining where checkout transactions belong.

### Acceptance and operations

- Warm north and show 18:00. Publish the closure and verify north returns 15:00 within five simulated seconds. Confirm that applying an older revision cannot restore 18:00.
- Flush or stop the cache in staging. North still returns revision 2, west returns 17:00, and an unknown branch returns 404. Record the cache hit and source-read counts for 20 repeated north lookups and identify the hot key.
- Restart the API with the same SQLite volume and a fresh cache. Verify the API response and page agree after the first source read. Document how the desk operator purges a single branch key.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
