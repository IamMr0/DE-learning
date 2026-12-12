# Study week 10 · Supporting lab 19 · Testing, release gates and experiment quality

Use the worked example for the [Week 10 production exercise](../production-exercises.md#week-10). The independent build below is additional practice.

[Course lesson](../course/19-operations.md#week-19-testing-cicd-and-experiments)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 19 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w19.py). It simulates promotion over a real batch pipeline. A corrupted payload fails the checksum gate and the approved 3,000-cent snapshot remains visible. Repairing the raw artifact passes reconciliation. Separate 100- and 1,000-row load probes reconcile to 250,000 and 2,500,000 cents. The displayed throughput depends on the machine. The experiment fixture has two unique A exposures, one unique B exposure, one duplicate and one variant conflict. The conflict blocks the input.

Run `python -m unittest discover -s project/tests -v` for the existing test suite, then use the lesson's load probe and CI workflow. Check that a release failure prevents promotion and record which validation runs before serving traffic.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/19` and open `/weeks/19`. Verify that the API returns `week: 19` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Transit rebate release gate

A transit operator needs a daily rebate tally and an assignment audit for a pilot notification. Seed a CSV `rebate_id,claim_date,amount_cents,status` with approved amounts 300 and 500 and a voided amount 400. Derive a corrupt candidate by modifying the payload after writing its checksum. Supply a separate pilot CSV `rider_id,variant` with exposures `r1,A`, `r2,B`, `r1,A`, `r3,A`, and `r3,B`.

Build a validation and promotion command that loads only approved candidate versions into SQLite and records candidate status. Implement unit, integration and end-to-end checks, with a smoke check of `GET /api/rebates` and a versioned results page. Add a CI job that refuses to promote on integrity or reconciliation failure. Measure throughput at two reproducible input sizes using a seeded generator that preserves unique business keys.

### Acceptance and operations

- The approved version totals 800 cents. The corrupt version fails the checksum test and leaves 800 cents visible. Correct it and promote only after the approved total matches an independent reference.
- Flag two repeated exposure rows and one variant conflict. Block conflicted data before experiment analysis. Record fixture sizes, elapsed time, throughput, environment and query mix for the load probes.
- In a staging release, prove that the API and page serve the same version. Demonstrate rollback to an earlier approved version and verify read compatibility with the restored data and schema.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
