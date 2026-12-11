# Week 23 Versioned contracts and lineage

[Weekly project guide](README.md) · [Course lesson](../course/19-operations.md#week-23-contracts-quality-metadata-and-lineage) · [Worked pipeline](../../project/weeks/w23.py)

## Run the worked project

From the repository root, build this week's published snapshot.

```text
python -m project.weeks --week 23 --output .lab/studio
```

Start the web app using the [shared startup steps](README.md#run-the-reference-product). Open `/weeks/23` and compare the result table with `GET /api/weeks/23` and `.lab/studio/week-23.json`. Check that the API returns week 23 and that its rows appear on the page. Run the publish command again to confirm the fixture output repeats. The CLI keeps the published snapshot and uses a temporary work directory for intermediate evidence.

The click feed produces a persisted quality report and a versioned status artifact. The job quarantines fixture lines 4 and 6, which are a duplicate and malformed JSON, then validates the six remaining messages. A simulated numeric product ID blocks candidate publication and preserves the prior artifact. The corrected candidate passes the gate.

Sales come from a separate pipeline. The lineage record maps `gross_sales_cents` to quantity, unit price, and status. The January 2 SQLite total reconciles to 3,250 cents from the verified raw partition.

## Independent project

### Recycling scale-ticket contract monitor

A municipal recycling analyst needs weekly inbound kilograms and evidence that each contractor's scale feed is usable. Generate JSON Lines with `ticket_id,received_at_utc,facility_code,material_code,net_kg`. Include two tickets of 120 and 80 kg, one repeated ID, and a second batch with a string weight. Specify ownership, uniqueness, units, required fields, and the policy for extra fields.

- Validate candidates against a versioned contract. Store quarantined records and safe reason codes in SQLite and transactionally promote a validated batch to the aggregate. Describe the lineage of kilograms by material.
- Expose published tonnage and quality counts with a GET endpoint. Show the accepted batch version, rejected count, age, and the owner for correction.
- Independently verify 200 kg after deduplication. Verify the string weight blocks publication under the active contract, recovers when corrected, and leaves a queryable decision record.
- Deploy the schema alongside the producer and reader as a versioned artifact. Demonstrate how the operator diagnoses a rejected contractor batch and rolls the reader back to its last compatible version.

Budget 1–2 hours to run and trace the worked example, 5–6 hours for the independent fixture, pipeline, persistence, API, and UI, and 2 hours for release and recovery. Reuse the Studio runner and table components where they fit. Keep your fixture and published output separate from the retail example.
