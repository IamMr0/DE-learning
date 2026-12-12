# Study week 1 · Supporting lab 2 · Python and tabular data

Use the worked example for the [Week 1 production exercise](../production-exercises.md#week-1). The independent build below is additional practice.

[Course lesson](../course/01-foundations.md#week-2-python-collections-and-tabular-data) · [Studio setup and release guide](README.md)

## Worked project

The [Python job](../../project/weeks/w02.py) reads the [click export](../../project/fixtures/events.jsonl), validates event shapes and timestamps, deduplicates by event ID, persists accepted and rejected lines, and joins counts to product names. It repairs the malformed row in a copy of the input and validates that replay accounts for every line.

From the repository root, publish the report.

```text
python -m project.weeks --week 2 --output .lab/studio
```

Use the [shared studio startup](README.md#run-the-reference-product). Compare [the week page](http://localhost:3000/weeks/2) with [its API](http://localhost:3000/api/weeks/2). Next.js reads the same published `week-02.json` snapshot for both routes.

Eight lines become six accepted, one duplicate, and one reject. After the simulated repair to line 6, seven are accepted, one is duplicate, and zero are rejected. Headphone views rise from three to four and notebook views stay at three.

### Deployment check

Check that the API and screen display both report columns. Run twice and compare the published JSON files. Review the public fields and keep raw event payloads and reject details in the job's private workspace.

## Independent project · Pump alarm triage

Give a facilities technician a dashboard of unique alarms by equipment zone and severity, plus the number of input records that need repair.

### Source fixture

Define JSON Lines with `alarm_id,pump_id,severity,observed_at,received_at`. Use a two-row pump lookup mapping P7 to East and P8 to West. Seed A1 (P7, high), A2 (P8, low), A3 (P7, high), a repeated delivery of A2, and A4 with a received time before its observed time. Use explicit UTC offsets and make A4 a high alarm for P8 after repair.

### Product to build

Stream the input line by line, validate required fields, look up pump zones, and track unique IDs with a set. Persist validated events and reject reason codes in separate SQLite tables keyed by alarm ID and source line respectively. Serve bounded summaries by zone and severity, and show accepted, duplicate and rejected counts in the screen.

### Acceptance and operations

Initial input should yield five raw lines, three accepted, one duplicate, and one rejection. East has two high alarms and West has one low alarm. Repair A4, replay twice, and verify West gains one high alarm with no extra rows on the second replay. Test an unknown pump and an invalid JSON line separately. Record the replay command and keep input payloads behind the job's access boundary.

Spend 2 hours on profiling and fixture design, 5 hours implementing the pipeline and UI, and 2 hours on validation and recovery.
