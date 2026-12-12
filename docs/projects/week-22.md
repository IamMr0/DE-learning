# Study week 8 · Supporting lab 22 · Least-privilege reporting

Use the worked example for the [Week 8 production exercise](../production-exercises.md#week-8). The independent build below is additional practice.

[Weekly project guide](README.md) · [Course lesson](../course/19-operations.md#week-22-identity-encryption-and-data-protection) · [Worked pipeline](../../project/weeks/w22.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 22 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/22` and compare the result table with `GET /api/weeks/22` and `.lab/studio/week-22.json`. Check that the API returns week 22 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The retail analyst needs per-day sales. The batch job saves fixture lines to SQLite and the reporting layer selects allowlisted columns through a read-only connection. The Studio snapshot contains aggregate values and access decisions.

Expect 3,000 and 3,250 cents for January 1 and 2. A request for `customer_id` triggers the application guard. A write using SQLite's read-only connection fails, and a subsequent sales read returns the original values. A fixture HMAC is stable under the same key and changes under rotation. For database-role and encryption evidence, use the PostgreSQL and encryption exercises in the linked lesson.

## Independent project

### Protected usage report for a language tutoring service

A coordinator needs minutes taught by day and subject. Create a synthetic CSV with `session_id,started_at_utc,subject_code,tutor_id,learner_contact,minutes,state`. Include two completed sessions of 25 and 35 minutes in one subject on one UTC day and a cancelled 20-minute session. Document which fields each service identity needs.

- Load the CSV under an ingest identity and materialize daily completed minutes in SQLite or PostgreSQL. Give the reader only the aggregate projection. Exercise database-level grants with PostgreSQL if you choose SQLite for the portable build and want to compare the boundaries.
- Expose a GET endpoint with bounded date and subject filters. Show totals and the last successful publication date. Keep contacts out of the published file, API errors, and UI.
- Use the 60-minute total as the fixture oracle. Send an unsupported column request and run a write with the serving credential. Verify denial, the same total after recovery, and absence of contact values in the HTTP payload.
- Deploy with distinct writer and reader identities or separate filesystem permissions for the SQLite files. Record how to revoke reader access and verify which operation fails after revocation.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
