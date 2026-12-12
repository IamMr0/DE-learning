# Study week 1 · Lab 1 · Development environment and source handoff

Complete the [Week 1 production exercise](../production-exercises.md#week-1) and its [roadmap assignments](../roadmap-by-week.md) alongside this project pair.

[Course lesson](../course/01-foundations.md#week-1-the-role-and-development-tools) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w01.py) writes a three-row order export, counts records with the CSV parser, starts a loopback file server on an available port, and compares the downloaded bytes with the original. Next.js serves the published check results.

From the repository root, publish the report.

```text
python -m project.weeks --week 1 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/1) with [its API](http://localhost:3000/api/weeks/1). Next.js reads the same published `week-01.json` snapshot for both routes.

The API and page show three data rows, HTTP 200 for the export, HTTP 404 for a missing path, and a refused connection after shutdown. The missing path and shutdown are intentional. The run verifies a successful fetch before failure and closes the listener before publishing the report.

### Deployment check

Start from a fresh terminal and run the command twice. Confirm the web process can read the reports directory and that the second run updates the same report path. Open the existing week URL after the Python process exits. The result should remain available through Next.js independently of the loopback fixture process.

## Independent project · Library drop-box handoff

Build a branch-level check-in counter for the library operations lead. The screen should show how many returns arrived from each branch and when the last complete export was received.

### Source fixture

Use an export named `returns.csv` with `receipt_id,branch,returned_at` and no patron fields. Seed `R1` and `R2` for North and `R3` for South on the same UTC date. Serve the fixture from a local HTTP server. Keep a variant with a misspelled header for the recovery drill.

### Product to build

Use a shell to inspect the header and count records, then write a Python fetch-and-validate job. Save each successful branch summary to a JSON snapshot using the studio's atomic publication pattern. Expose a read-only summary API and render the branch counts, total, and freshness in a page. Keep the fixture, job and page in separate reviewable Git changes.

### Acceptance and operations

Verify North has two returns, South has one, and the total is three. Request the wrong source path, then try the bad-header file. In both cases, confirm the job fails visibly and the last good report remains readable. Restore the correct URL and header, verify the report refreshes, and record the source URL, output path, service startup command, and health URL.

Spend 2 hours on the environment and worked slice, 5 hours on the library job and screen, and 2 hours on clean startup and recovery.
