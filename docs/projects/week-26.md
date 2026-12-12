# Study week 9 · Supporting lab 26 · Reverse ETL retries and reconciliation

Use the worked example for the [Week 9 production exercise](../production-exercises.md#week-9). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/25-serving.md#week-26-reverse-etl-and-destination-reconciliation) · [Worked pipeline](../../project/weeks/w26.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 26 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/26` and compare the result table with `GET /api/weeks/26` and `.lab/studio/week-26.json`. Check that the API returns week 26 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The first day's warehouse data yields one segment member. Loading the second day makes two eligible. A simulated failure before the mock CRM commits leaves one visible member. A second simulation loses the acknowledgment after the commit. The destination already has two members, and retrying converges to those same two rows. The API and UI publish counts for each phase.

## Independent project

### Maintenance work queue for greenhouse irrigation

A greenhouse maintenance lead needs one destination work item per valve due for inspection. Create a CSV with `valve_key,greenhouse_id,last_inspected_at_utc,next_due_at_utc,decommissioned`. At a fixed clock, make two valves overdue, one future-due, and one decommissioned. Add a later inspection that makes one overdue valve current.

- Build a due segment from the warehouse at a bounded cutoff. Use a stable destination key in a SQLite mock and persist destination acknowledgments. Reconcile both additions and removals against intended membership.
- Expose intended, delivered, and pending counts and a GET list of actionable work items. Show reconciliation status and a safe retry state.
- Deliver two work items. Lose the mock response after committing the second, retry, and verify exactly two rows. Ingest the later inspection, sync, and verify exactly one work item remains.
- Publish a delivery runbook covering identity mapping, replay keys, and how to inspect an ambiguous remote result. Verify that the serving identity cannot mutate the queue.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
