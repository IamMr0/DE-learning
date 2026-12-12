# Study week 8 · Supporting lab 24 · Suppression during restore

Use the worked example for the [Week 8 production exercise](../production-exercises.md#week-8). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/19-operations.md#week-24-privacy-retention-and-downstream-deletion) · [Worked pipeline](../../project/weeks/w24.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 24 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/24` and compare the result table with `GET /api/weeks/24` and `.lab/studio/week-24.json`. Check that the API returns week 24 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The local CRM mock starts with two active rows. The job takes a SQLite backup, suppresses one row with a stable request ID, and repeats the request. A sales replay and activation still leave one row. Restoring the old backup returns two rows inside the isolated recovery directory. Replaying the external ledger and syncing restores the expected one-row destination before the count is published.

The Studio table shows only counts. The example is a downstream-suppression simulation. The retail raw and warehouse histories have their own retention requirements.

## Independent project

### Mailing-list suppression for a community arts center

A membership operator needs a delivery count they can trust after a backup restore. Create synthetic JSON Lines of `member_key,synthetic_email,opt_in_at_utc,event_version` and a separate request feed of `request_id,member_key,requested_at_utc`. Use three subscribers, one revocation, and the same request delivered twice.

- Build an eligible-recipient projection in SQLite with a separate durable revocation ledger. Write the sync so an old membership export cannot reactivate a revoked recipient. Define retention for source, projection, ledger, and backup.
- Expose an aggregate eligibility and pending-request endpoint. Show the last applied request time and a restore-in-progress state with operator actions in the UI.
- Show three eligible before revocation and two after. Restore a backup with three, replay the external ledger, and verify two eligible before reopening the reader. Prove the repeated request leaves one audit record and two eligible recipients.
- Document backup access, request-ID collision handling, and the order in which to restore, replay, verify, and reopen publication. Verify that a deployment cannot publish a restored stale audience until the ledger checkpoint is applied.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
