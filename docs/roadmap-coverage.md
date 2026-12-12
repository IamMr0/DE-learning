# Data Engineer Roadmap Coverage

The [ten-week assessment map](roadmap-by-week.md) assigns required evidence to all **184 live knowledge nodes**, plus the bundled PDF's standalone Streaming, Machine Learning and MLOps topics. The [learning plan](learning-plan.md) pairs one worked retail lab with an independent product each week. Budget **18–24 hours per week, 180–240 hours total**, for both the project and the required evidence. Lab numbers in lesson links refer to the original 32-lab library. Study weeks refer to the ten-week sequence.

## Source and version

The inventory uses the previously verified public graph snapshot fetched on **2026-12-11**. It has `updatedAt` `2026-11-20T17:14:31.556Z`, ETag `W/"22976-4rotG7qa7z6hI5M8cwi5GwnjUj4"` and SHA-256 `c1fdcc1d974f491b7d93e9e3c9ef8cc95aff623761b0ae965edf27bac45749d4` for the saved response. Its 258 nodes and 73 edges include **41 topics and 143 subtopics**. Layout elements, text labels, and links to entire prerequisite and related roadmaps are outside the 184 knowledge nodes. The sequence assesses Python for Data Analysis and SQL through their prerequisite checks. Cloud-provider labels group required service comparisons, and the roadmap's governance and security headings group the required nodes assigned to Week 8. [Interactive roadmap](https://roadmap.sh/data-engineer) · [Graph JSON](https://roadmap.sh/api/v1-official-roadmap/data-engineer)

The [bundled PDF](data-engineer.pdf) has metadata dated 2025-09-05. Its standalone Streaming item is assessed in Week 7 and its Machine Learning and MLOps items in Week 9. The live graph calls the workflow tool Prefect, printed “Perfect” in the PDF. The graph's “Tableu” label is retained in the inventory and assessed as Tableau.

The five repeated labels are tracked by ID. The two Data Engineering Lifecycle nodes are the introduction summary and the full lifecycle. Snowflake is assessed separately for warehouse and lakehouse design. The two HDFS nodes cover block reporting and filesystem use in a Hadoop job. The two Kubernetes nodes cover scheduling and Job operations. The two Data Quality nodes cover acceptance gating and recovery verification.

## What completing ten weeks demonstrates

The required assessments total **42 Implement, 23 Operate, 38 Explain and 81 Compare** across the live graph. The vendor comparisons require workload-specific evidence for every named product. Run the representative implementation and use the same workload, correctness conditions and recovery needs when evaluating alternatives.

- **Assigned** means the ten-week plan requires the evidence. Some checks require changes you build independently.
- **Worked** means the repository supplies code, a fixture or a guided run. Capture the result from your own run to satisfy an assignment.
- **Simulated** means the result comes from a model, fixture or compatible service. Record the simulated boundary explicitly. A real local service can provide service-backed evidence for one behavior while using a synthetic fault or fixture.

| Study week | Worked material | Assigned evidence and execution boundary |
| --- | --- | --- |
| 1 · Foundations | Python validation, pandas, local Git and shell, HTTP fixtures. [Labs 1–2](course/01-foundations.md) | Independent library counts, a reviewed GitHub conflict resolution, Linux and network diagnosis, and three language comparisons. |
| 2 · SQL and relational systems | Relational query fixtures, PostgreSQL transactions, indexing and restore. [Labs 3–4](course/01-foundations.md#week-3-sql-query-construction) | Correct-grain occupancy, index plans, transaction rollback, and a local partition simulation. Engine alternatives are design comparisons. |
| 3 · Ingestion | Paged HTTP, PostgreSQL extraction, cursor and repeatable dated ETL. [Labs 5–6](course/01-foundations.md#week-5-source-contracts-http-and-snapshots) | Independent meter correction plus log, mobile and IoT collection with synthetic inputs, replay checks and an ingest-mode decision. |
| 4 · Warehousing and NoSQL | Local PostgreSQL/dbt, dimensional history, Parquet and Delta, Redis expiry. [Labs 7–11](course/07-storage.md) | Reconcile an incremental dbt correction to full refresh. Operate local Redis, and submit architecture and vendor decisions with concrete access or query patterns. Managed warehouse and other NoSQL deployments are beyond the assigned comparison depth. |
| 5 · Cloud, scheduling and IaC | Lab 13 has a scheduler simulation, a separate Airflow DAG and a storage exercise. The IaC lesson supplies a local module and an AWS policy example. [Lab 13](projects/week-13.md) · [IaC lesson](course/19-operations.md#week-20-infrastructure-as-code) | Show the real Airflow scheduler's logical-date failure and recovery. Run the required S3-compatible access drill and map its scope to cloud IAM. Operate one local IaC CLI and compare cloud services in a common design. |
| 6 · Distributed processing | Local MapReduce concepts, a Hadoop Streaming mapper/reducer, local Spark plans and a kind Job manifest. [Labs 14–15 and 18](course/13-processing.md#week-14-clusters-hadoop-and-mapreduce) | Use pseudo-distributed HDFS and YARN for the cluster records and kind for the Job failure and recovery. Label Spark's execution mode. A local Spark plan comparison establishes join behavior on the fixture and leaves multi-executor behavior to a cluster run. |
| 7 · Messaging, streaming and CDC | Lab 16 includes a retained-log simulation and Kafka material. Lab 17 uses event windows and snapshot-plus-offset CDC. [Lab 16](projects/week-16.md) · [Lab 17 lesson](course/13-processing.md#week-17-event-time-windows-and-cdc) | Run the required multi-partition Kafka failover drill with real local consumers, demonstrate a bounded late correction and label snapshot/offset evidence as simulated CDC. Log-based database replication needs a separate service run to demonstrate. |
| 8 · Observability, protection and governance | Lab 23 has contract and static lineage fixtures and a Prometheus drill. The security and privacy labs cover PostgreSQL grants, encryption and SQLite restore with a suppression ledger. [Lab 23](projects/week-23.md) · [Operations lessons](course/19-operations.md) | Run the required Prometheus incident using the real local alert engine and a controlled freshness fault. Add separate login checks, masking, token mapping, run-level lineage and independent contract consumption. Verify deletion replay on synthetic records. |
| 9 · BI, activation and ML | Local Streamlit, mock CRM, point-in-time features, versioned scoring and MLflow tracking. [Labs 25–28](course/25-serving.md) | Independently reconcile the dashboard and trace activation, leakage, drift and rollback. Managed BI and activation products receive decision evidence. The CRM evidence is a synthetic destination exercise. |
| 10 · Delivery and capstone | GitHub Actions tests, a load probe, the portable retail capstone and generated file/SQLite flash-sale drill. [Testing lesson](course/19-operations.md#week-19-testing-cicd-and-experiments) · [Capstone](capstone.md) | Exercise the required test levels and immutable-artifact promotion and rollback, run the flash-sale drill and verify the independent tracker cleanly reproduces 1,000 cleared meters. Record which services the release used. |

The three required runbooks cover the storage reader boundary, consumer failover, and stale publication. Record the access or incident checks, verification and cleanup in each drill's evidence. [S3 access · Study Week 5](projects/week-13.md#required-cloud-storage-access-drill) · [Kafka failover · Study Week 7](projects/week-16.md#required-production-drill--kafka-consumer-recovery) · [Prometheus stale data · Study Week 8](projects/week-23.md#required-on-call-production-drill)

### Partition and consistency

Use two local replica processes seeded with the same synthetic product price. Suspend replication and update the primary. Read the reachable replica in one mode that serves its stale value, then use a mode that rejects reads while replica state is uncertain. Restore replication and verify both replicas converge to the new price. Save requests and responses from before, during and after the partition and state what availability and consistency each mode gave the reader. This exercise simulates the partition and read policies.

## Supporting exercise procedures

These procedures use the original lab numbers. The weekly production guide and assessment map specify the required evidence and service profile for each study week.

### Week 1 Git review and conflict resolution

Create two practice branches that edit the same line of the source contract. Open a pull request in a practice repo and review the diff. Resolve the conflict on the branch, merge, and show that the final contract contains the intended fields from both edits and the branch history records the resolution.

### Week 4 CAP during a partition

Use two local replica processes with a single product price. Disconnect their replication path and update the primary. In one mode, serve the reachable replica's stale price. In a second mode, reject its read while replication state is uncertain. Restore replication and verify both replicas converge to the new price. Save requests and outcomes before, during, and after the partition.

### Week 5 Log mobile and IoT collection

Ingest a synthetic app log, a buffered mobile batch, and an out-of-order sensor feed behind separate source contracts. Include the same mobile event twice, one late but valid sensor event, and one malformed log line. Normalize valid records with source, source-scoped ID, event time, and ingestion time. Verify one duplicate and one reject, account for all input rows, and prove replay publishes no additional IDs.

### Week 10 Managed warehouse query

Load the two dated retail fixtures into a disposable partitioned BigQuery dataset. Run the independent completed-order totals query and save the query result and bytes scanned with and without a date predicate on the same projection. Check USD 30.00 and USD 32.50 for the two days and record how partition pruning affected the scan. Remove the lab dataset when finished. [Week 10 design assignment](07-12-storage-and-modeling.md#week-10-warehouse-lakehouse-and-data-architectures)

### Week 11 Document store access pattern

Load the product fixture into local MongoDB, create a category index, and query the catalog by category. Repeat a price upsert by product ID and assert one document remains for that ID. Capture `explain` with and without the index on an expanded fixture. Compare the result with Redis exact-key lookup and identify which fields the query used.

### Week 12 Cloud storage and IAM

Use the Week 20 AWS example in a disposable account or use an S3-compatible lab that can enforce the same policy conditions. Upload one checksummed validated file and one raw file under separate prefixes. As the scoped reader, fetch the validated file and confirm its digest. Verify raw access is denied and anonymous reads are denied. Keep request results and teardown evidence. Record emulator results as local evidence when using that route.

### Week 13 Airflow and dbt handoff

Point the existing DAG's load task at local PostgreSQL sources declared in dbt, then add a `dbt build` task before reconciliation. Make a designated fixture break a dbt model test and verify the downstream reconciliation task waits for successful dbt completion. Restore the fixture and rerun the same logical interval. Verify the two mart days report 3,000 and 3,250 cents and no repeated line keys.

### Week 14 HDFS and YARN

On a disposable pseudo-distributed Hadoop cluster with HDFS and YARN, upload the Week 14 hot-key fixture to HDFS and submit the provided mapper and reducer with Hadoop Streaming. Save `hdfs fsck` block information, the YARN application report and counters, and the output. Verify P1 appears eight times, P2–P4 appear once each, and totals match the local reference.

### Week 15 Spark on multiple executors

Run the same Week 15 fixture and two join plans on a small Spark standalone cluster with at least two executors. Seed or repartition one skewed product, capture task counts and shuffle bytes from the Spark UI, and compare them with local-mode results. At 1,000 repeats, both plans must still match the reference counts of 13,000 Electronics and 3,000 Stationery rows.

### Week 16 Kafka partitions and resume

Send keyed events to two partitions and keep checkpoints by topic and partition. Use two group members and stop one after its sink commit and before acknowledging its offset. Verify reassignment replays the affected offset, equal offset numbers on different partitions both survive, and the final sink contains each valid event ID once. Check assignment and offset evidence per partition.

### Week 17 Hybrid correction and source CDC

- Replay a late event that the fast stream path excluded. Recompute that bounded UTC window from raw input using the Week 6 replacement approach, publish the corrected aggregate, and rerun the backfill. The selected window gains one view exactly once and neighboring windows stay the same.
- Replace the snapshot-and-offset simulation with a local PostgreSQL logical-decoding connector. Take an initial snapshot while writing one insert, one update, and one delete. Restart the consumer after the sink commit but before recording the source checkpoint. Compare final sink keys and values with PostgreSQL and record the snapshot boundary and last processed log position.

### Week 18 Kubernetes service readiness

Deploy a local metrics exporter behind a kind Service with an HTTP readiness probe and seeded data. Break the readiness path and confirm the Pod can run while the Service has no ready endpoint for it. Fix the path, wait for rollout, and verify a request through the Service returns the expected freshness metric.

### Week 19 Artifact promotion and rollback

Have CI build a versioned image after the course checks pass and record its digest in a lab deployment manifest. Promote the same digest to a kind test namespace and smoke-test it. Promote a second digest that fails the smoke check, restore the first digest, and verify the original fixture output and resolved image digest return.

### Week 22 Authentication masking and tokenization

Create separate login roles for a synthetic service and BI reader. Add a BI view that masks an identifier and a token mapping table accessible only to the service. Verify separate login behavior, the expected masked output and repeatable tokens, a successful service lookup, and denied BI reads of the mapping and raw identifier. Use the existing encryption lab to compare what key rotation changes.

### Week 23 Runtime lineage and interoperability

Emit OpenLineage-compatible START and COMPLETE or FAIL records from one batch run, using its real run ID and actual input and output dataset names. Validate the records and trace `gross_sales` to its inputs. Export the mart to Parquet and have DuckDB read it using the same documented UTC date, integer cents, and grain. Assert the sales results agree and an incompatible field type fails validation.

### Week 24 Restore and deletion replay

Take a local snapshot before suppressing synthetic customer C1. Restore it to a new working directory and reapply the deletion ledger before serving. Add a serving query that applies the same suppression policy as the export. Replay the old source and verify that both paths exclude C1, C2 stays present, and the opaque request ID records one effective deletion after a repeat request.

## Verify the inventory

Compare the assessment Markdown with a saved response from the [graph endpoint](https://roadmap.sh/api/v1-official-roadmap/data-engineer). Run the following from the repository root using Python 3. Replace `roadmap-graph.json` with the path to the saved snapshot. The check verifies IDs, types, labels, depth values, week assignments and study links. It checks the inventory rather than whether a learner has passed the assessments.

```python
# Save this checker outside the repo and run:
# python check_roadmap.py path/to/roadmap-graph.json
import json
import re
import sys
from collections import Counter
from pathlib import Path

graph = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
knowledge = [node for node in graph["nodes"] if node["type"] in {"topic", "subtopic"}]
assert Counter(node["type"] for node in knowledge) == {"topic": 41, "subtopic": 143}
expected = {node["id"]: (node["type"], node["data"]["label"].strip()) for node in knowledge}
assert len(expected) == len(knowledge), "Duplicate node ID in graph"

doc = Path("docs/roadmap-by-week.md")
week = None
weeks = []
rows = {}
depths = Counter()
for line in doc.read_text(encoding="utf-8").splitlines():
    heading = re.match(r"^## Week (\d+) ", line)
    if heading:
        week = int(heading[1])
        weeks.append(week)
    if not line.startswith("| `"):
        continue
    node, kind, label, depth, evidence, study = (
        column.strip() for column in line.strip("|").split("|")
    )
    node_id = node.strip("`")
    assert week in range(1, 11), node_id
    assert node_id not in rows, f"Duplicate row for {node_id}"
    assert depth in {"Implement", "Operate", "Explain", "Compare"}, (node_id, depth)
    study_paths = re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", study)
    assert evidence and study_paths, node_id
    assert all((doc.parent / path).is_file() for path in study_paths), (node_id, study_paths)
    rows[node_id] = (kind, label)
    depths[depth] += 1

assert weeks == list(range(1, 11)), weeks
assert rows.keys() == expected.keys(), {
    "missing": sorted(expected.keys() - rows.keys()),
    "extra": sorted(rows.keys() - expected.keys()),
}
assert rows == expected, {node: (rows[node], value) for node, value in expected.items() if rows[node] != value}
print(f"Verified {len(rows)} nodes across {len(weeks)} weeks: {dict(depths)}")
```
