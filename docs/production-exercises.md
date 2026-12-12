# Ten required production exercises

Complete one exercise alongside each independent project. Start from the repository root. Run a worked fixture with `python -m project.weeks --lab ID`, then use the linked service instructions for the operational steps. Keep the reference system and the learner-built product in separate work directories. Use disposable local services and synthetic records.

In `learner/week-NN/evidence.md`, record the runtime and version, input size, business invariant, injected fault, observed failure, recovery command and independent verification. Include a query, metric or API response from before and after recovery. Mark a service drill complete when its service actually ran. The [roadmap assignments](roadmap-by-week.md) give the design decisions to explain alongside the exercise.

## Week 1

**Source outage and replay.** Serve the three-row CSV and record a successful fetch. Request a missing file, stop the source, and run the library check-in job against that URL. Restart with a malformed header, then with valid data. Verify North has two returns, South has one, and the last good snapshot survives both failures. Run Lab 2 and reconcile raw records to accepted, rejected and duplicate counts. Save the HTTP statuses, connection error and last-good checksum. Resolve a conflicting schema edit on two local Git branches and show the final contract in the merged diff. [Library brief](projects/week-01.md) · [Parser fixture](projects/week-02.md) · [Foundation exercises](01-06-foundations.md)

## Week 2

**Database transaction and restore.** Work on a disposable PostgreSQL database. Seed the ferry fixture, capture its totals and an indexed lookup plan, then use two sessions to observe an uncommitted update. Roll back an invalid booking-group write. Dump the fixture and restore to a second database. Re-run the grouped query in each database, including the zero-booking route. Harbor must retain two boarded bookings and seven passengers, Island zero. Explain the stale-read versus failed-read choice during a partition using the replica exercise. [Ferry brief](projects/week-03.md) · [Indexes, transactions and backup](projects/week-04.md) · [Partition exercise](roadmap-coverage.md#week-4-cap-during-a-partition)

## Week 3

**Dropped source page and late batch correction.** Run Lab 5 and record the transient 503 and 429 responses, terminal page failure, unchanged snapshot and recovered cursor. Two records sharing a timestamp must both survive. In the meter importer, fail before committing the corrected Jan 2 partition. Confirm both dates still show 100 liters, then retry twice and verify 100 and 80 liters. Extend the source contract to classify one buffered mobile duplicate, one malformed log line and one late IoT record by source ID and event time. [Meter brief](projects/week-06.md) · [Paged-source fixture](projects/week-05.md) · [Collection exercise](roadmap-coverage.md#week-5-log-mobile-and-iot-collection)

## Week 4

**Warehouse correction and stale reads.** Run the PostgreSQL/dbt full and incremental builds. Introduce the response-time correction, miss its interval once, then replay it. The day-two ticket average must move from 30 to 25 minutes and agree with the full refresh. Use Lab 7 to trace a fact on each side of a dimension change, Lab 10 to read both versions of a published snapshot, and Lab 11 to demonstrate an expired cache entry. Record which store is authoritative and when invalidation is safe. [dbt commands](course/07-storage.md#week-8-dbt-and-incremental-transformations) · [History](projects/week-07.md) · [Versioned storage](projects/week-10.md) · [NoSQL access](projects/week-11.md)

## Week 5

**Scoped storage, drift and a failed workflow.** Complete the storage-access drill in Lab 13. Save evidence of the allowed curated read, matching content digest, denied raw read of an existing object, denied anonymous read and teardown. Run the retail Airflow DAG for both logical dates, force the publish task to fail before commit in a private exercise copy, then recover only that interval. Confirm 3,000 and 3,250 cents with the independent query. Reproduce and repair drift in the local Terraform or OpenTofu profile. Use Lab 12's quantities and rates to explain how the design and bill would change on AWS, Azure and Google Cloud. [Storage access runbook](projects/week-13.md#required-cloud-storage-access-drill) · [Airflow setup](course/13-processing.md#week-13-scheduling-retries-and-backfills) · [Cloud cost](projects/week-12.md) · [IaC](course/19-operations.md#week-20-infrastructure-as-code)

## Week 6

**Skew, pruning and cluster failure.** Use Lab 9 to inspect a date-pruned read and Lab 14 to identify a hot reducer. Run the bike-share fixture with PySpark at 10,000 and 100,000 trips. Compare shuffle and broadcast plans, elapsed time, partitions and output files. Remove station C, reject the orphaned input, restore the mapping and reconcile 90,000 central and 10,000 outer trips at the larger size. Run the retail container as a Job in kind, inspect a failed Job and its logs, then run a corrected Job to completion. Explain where HDFS and YARN would place storage and scheduling responsibilities. [Spark project](projects/week-15.md) · [Files](projects/week-09.md) · [MapReduce](projects/week-14.md) · [Kubernetes commands](course/13-processing.md#week-18-containers-and-cluster-orchestration)

## Week 7

**Broker failure boundary and stream repair.** Complete the real Kafka drill in Lab 16. Capture partition ownership and committed offsets before the fault, reassignment after losing a group member, final per-partition lag and the independent sink count. Equal numeric offsets from different partitions must both survive. Use Lab 17 to classify a boundary-time record and detect a gap in a simulated change log. Repair a late window from raw data; a second repair must leave the corrected window and its neighbors unchanged. Reconcile the independent dispatch project after restart. [Kafka recovery runbook](projects/week-16.md#required-production-drill--kafka-consumer-recovery) · [Event time and CDC](projects/week-17.md) · [Replay and serving](projects/week-30.md)

## Week 8

**On-call response, access and deletion.** Complete the freshness incident in Lab 23. Record the signal, firing alert, affected partition, last good publication, targeted recovery and cleared alert. Verify that the sibling partition stayed stable. Run the PostgreSQL access exercise with a reporting role and demonstrate an allowed aggregate read and denied raw read. Restore the pre-deletion CRM snapshot in isolation, reapply the external ledger, then confirm only C2 is eligible. For the recycling project, trace 200 kg back to its two input records and preserve the good total when a string weight arrives. [On-call runbook](projects/week-23.md#required-on-call-production-drill) · [Recorded incident](projects/week-23-on-call-evidence.md) · [Access controls](course/19-operations.md#week-22-identity-encryption-and-data-protection) · [Suppression drill](projects/week-24.md)

## Week 9

**Failed downstream delivery and model rollback.** Reconcile the dashboard's 650 cents and two rides at the correct grain. In Lab 26, lose the destination acknowledgment after commit and retry. Verify the same two eligible destination rows remain. Use Lab 27 to exclude data arriving after a prediction cutoff from its feature set. In Lab 28, record the dataset and model versions, trigger drift, restore the previous model pointer and reproduce its score. Explain the consumer impact of a stale BI metric, stale activation and stale prediction separately. [BI project](projects/week-25.md) · [Reverse ETL](projects/week-26.md) · [Temporal features](projects/week-27.md) · [MLOps](projects/week-28.md)

## Week 10

**Promote, break and recover a release under load.** Build and test from a clean checkout. Run `python -m unittest discover -s project/tests -v` and `python -m project --work .lab/final workload`. Retain the workload's `acceptance.json`, input size, elapsed time, lag or replay counts, and reconciled sales. Use Labs 19, 29 and 31 to inspect release gates, corrected partitions and incident evidence. Promote a versioned artifact to an isolated staging profile, check its API and UI, introduce a release that fails the smoke check, then roll back to the recorded good artifact. Verify the served version and independent totals. Finish the snow tracker by reproducing 1,000 meters and two cleared segments twice and recording observed recovery time. [Capstone brief](projects/week-32.md) · [Flash-sale workload](capstone.md#run-the-flash-sale-workload) · [Artifact promotion](roadmap-coverage.md#week-19-artifact-promotion-and-rollback) · [Test types and experiments](course/19-operations.md#week-19-testing-cicd-and-experiments)
