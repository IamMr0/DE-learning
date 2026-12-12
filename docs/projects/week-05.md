# Study week 3 · Supporting lab 5 · Source contracts, HTTP, and snapshots

Use the worked example for the [Week 3 production exercise](../production-exercises.md#week-3). The independent build below is additional practice.

[Course lesson](../course/01-foundations.md#week-5-source-contracts-http-and-snapshots) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w05.py) runs the [catalog client](../../project/ingest.py) against a real loopback HTTP endpoint with scripted response codes. It resumes a tied timestamp by product ID, publishes the cursor with the catalog in one file, and verifies one separate order snapshot against its raw file manifest.

From the repository root, publish the report.

```text
python -m project.weeks --week 5 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/5) with [its API](http://localhost:3000/api/weeks/5). Next.js reads the same published `week-05.json` snapshot for both routes.

The successful extraction sees `503, 429, 200, 200` and saves P1 and P2 with cursor P2. A simulated terminal second-page error sees `200, 404` and leaves the snapshot unchanged. The retry sees `200, 200`. The Jan 1 order partition has four rows and a verified SHA-256 digest.

### Deployment check

Verify the request sequence and raw count are visible in the API and page. Repeat from a clean report directory. The web process needs only read access to the published report, while the extractor needs access to its source and a writable staging location.

## Independent project · Greenhouse inspection synchronization

Build a dashboard for a greenhouse supervisor who needs the latest inspection result by house, including the last complete synchronization time.

### Source fixture

Serve a local paginated endpoint returning `inspection_id,house_id,inspected_at,updated_at,result` with stable order by `(updated_at,inspection_id)`. Put I1 (G1 pass) and I2 (G2 hold) on opposite pages with identical update timestamps. Supply a later I3 (G2 pass) in a second fixture revision. Use `next_page` and record a frozen upper timestamp per attempt.

### Product to build

Fetch with a timeout and bounded retries, and reject a cursor cycle. Stage pages, validate their count and digest, and commit the complete raw snapshot and compound cursor together. Project the latest inspection for each house into a persisted view. Reuse the studio API shell to serve results and show freshness and status.

### Acceptance and operations

Verify the initial snapshot displays G1 pass and G2 hold with both tied inspections present. Inject a second-page 429 followed by success and confirm a single complete publication. Stop a refresh with a terminal second-page failure and compare snapshot and cursor hashes. Retry the revision and verify G2 becomes pass while I1 and I2 remain stored once. Record the retry ceiling and recovery command.

Spend 2 hours tracing the existing client, 5 hours on pagination and the inspection view, and 2 hours on deployment and failure drills.
