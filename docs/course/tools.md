# Data Engineering Tool and Design Comparisons

[Course home](../../project/README.md) · [Roadmap coverage](../roadmap-coverage.md)

Use the same sample workload when comparing tools. Record the interface, correctness guarantees, failure recovery, operating responsibility, and cost drivers. The course implements a representative tool for each major workflow. These comparisons help you recognize the other choices when you encounter them.

## Programming languages

The same aggregation can run in a short Python script or in a compiled service. Input schema and expected output stay portable. Each example below returns two P1 records and one P2 record.

```python
from collections import Counter

print(Counter(["P1", "P2", "P1"]))
```

```java
import java.util.Map;
import java.util.TreeMap;

class Count {
    public static void main(String[] args) {
        Map<String, Integer> counts = new TreeMap<>();
        for (String key : new String[] {"P1", "P2", "P1"}) {
            counts.merge(key, 1, Integer::sum);
        }
        System.out.println(counts);
    }
}
```

```scala
object Count {
  def main(args: Array[String]): Unit = {
    val counts = List("P1", "P2", "P1").groupMapReduce(identity)(_ => 1)(_ + _)
    println(counts.toSeq.sorted)
  }
}
```

```go
package main

import "fmt"

func main() {
    counts := map[string]int{}
    for _, key := range []string{"P1", "P2", "P1"} {
        counts[key]++
    }
    fmt.Println(counts["P1"], counts["P2"])
}
```

Save the Java example as `Count.java` and run `java Count.java` with a modern JDK. Save the Scala example as `Count.scala` and use `scala run Count.scala` with Scala CLI. Save the Go example as `count.go` and use `go run count.go`. Compare startup, deployment, common data libraries, type checks, and how the language handles I/O concurrency. Move a producer between languages by preserving its validation, serialization, and retry contract.

## Relational databases

| Engine | Typical reason to study it | Verify in a migration exercise |
| --- | --- | --- |
| PostgreSQL | General-purpose transactions, strong SQL features, extensions | MVCC, index types, query plans, logical change capture |
| MySQL | Common operational deployments and InnoDB | Isolation settings, replication, SQL modes, and binlog position |
| MariaDB | MySQL lineage with its own features and release behavior | Engine-specific SQL, replication, and client compatibility |
| Amazon Aurora | Managed MySQL- or PostgreSQL-compatible clusters on AWS | Failover, endpoints, extensions, recovery, and workload cost |
| Oracle Database | Enterprise transactional and analytical environments | Oracle SQL dialect, execution plans, licensing, and change capture |
| Microsoft SQL Server | Microsoft data stack and T-SQL | Snapshot settings, indexing, SQL Server Agent, and CDC |

The [fixture query pack](../../project/sql/queries.sql) uses largely portable SQL. Run one report in another engine and compare date conversion, identifiers, pagination, and plans. Write source-specific DDL or connection setup separately to keep metric meaning identical. Replicas help distribute certain reads and recover from failure. Their lag matters when deciding whether readers need the most recent writes.

## NoSQL families

| Family | Roadmap tools | Shop example and design concern |
| --- | --- | --- |
| Document and search | MongoDB, CouchDB, Azure Cosmos DB, Elasticsearch | Store product details read together, or index free text. Compare document updates, query indexes, conflict handling, and search-index lag. |
| Wide-column | Cassandra, Bigtable, HBase | Retrieve a bounded range of click events per merchandising key and day. Design for active partitions and bounded row size. |
| Graph | Neo4j, Amazon Neptune | Find paths among products and synthetic browsing sessions. Evaluate traversal fan-out and controlled depth. |
| Key-value and cache | Redis, Memcached, DynamoDB | Read one product rapidly by key. Choose replication, TTL, eviction, conditional writes, and durability for the workload. |

Illustrate each access pattern using the smallest possible query or key. MongoDB accepts a document filter such as `db.products.find({category: "Electronics"})`. In Cassandra, choose `PRIMARY KEY ((shop_id, event_day), event_time, event_id)` for a query scoped to one shop and day, then test hot shops. In a Cypher graph, `MATCH (s:Session)-[:VIEWED]->(p:Product) RETURN p.id, count(s)` shows a traversal and aggregation. With Redis, `GET product:P1` uses the key directly. In a DynamoDB design, a conditional put can reject an accidental overwrite. Match the condition to the business key semantics and compare behavior under retry.

## Analytical platforms and architectures

| Platform | Workload lens | Document before choosing |
| --- | --- | --- |
| BigQuery | Managed analytical SQL with partitioning and clustered storage | Bytes scanned or capacity usage, location, data-access model |
| Snowflake | Analytical workloads with independent virtual warehouses and multiple sharing patterns | Warehouse sizing and suspension, storage and compute, governance |
| Redshift | AWS analytical SQL with distributed and serverless options | Distribution and sort choices where applicable, workload isolation, S3 integration |
| Databricks and Delta Lake | Common storage and compute patterns for batch, streaming, and ML | Table evolution, file sizing, metadata and compute ownership |
| Snowflake lakehouse options and Onehouse | Query or manage data across a lakehouse architecture | Catalog control, table format, cross-engine behavior, and portability |

Query one dated partition with an explicit projection. Compare how you would materialize the same daily mart in every option.

```sql
SELECT product_id, SUM(sales_cents) AS gross_sales_cents
FROM fact_order_line
WHERE date = '2025-01-02' AND status = 'completed'
GROUP BY product_id;
```

Design a mesh when departments own their data products and there is a common interoperability policy. A fabric emphasizes integrated discovery and access. A hub handles managed exchange through a shared center. These patterns can coexist. Map the shop's ingestion contract, metric ownership, lineage, and permissions in each design.

## Messaging and orchestration

| Tool | Main abstraction to study |
| --- | --- |
| Airflow | Scheduled DAG runs and tasks tied to logical intervals |
| Prefect | Python flows and tasks with runtime state and deployments |
| Luigi | Tasks that declare dependencies and completion targets |
| dbt | SQL model graph, materializations, and data tests |
| Kafka | Partitioned retained log with consumer groups and offsets |
| RabbitMQ | Exchange routing, queues, acknowledgments, and dead lettering |
| SQS | Visibility timeout, retries, and managed queue semantics |
| SNS | Topics and subscription fan-out, often paired with SQS |

Use one small contract everywhere. Here is the consumer-side sequence behind the [Kafka implementation](../../project/integrations/kafka_lab.py).

```text
read message and stable identifier
validate the payload
write the result and identifier in one durable sink transaction
acknowledge the message or commit the offset
```

On an exhausted retry, record a sanitized error, source locator, and replay policy. Compare a broker's acknowledgement rules with the sink's commit boundary. For a batch orchestrator, pass a date or durable output pointer between tasks. Use framework retries on the same input and distinguish task retry from a backfill across dates.

## Delivery monitoring and infrastructure

| Tool group | Alternatives and selection questions |
| --- | --- |
| Container scheduling | Docker runs containers. Kubernetes schedules workloads. GKE and EKS manage control planes. YARN schedules Hadoop ecosystem applications. Compare network identity, worker isolation, state, and operator responsibility. |
| CI and GitOps | GitHub Actions, GitLab CI, and CircleCI execute build and test steps. Argo CD reconciles Kubernetes resources against Git. Determine who makes artifacts and who promotes or reconciles them. |
| Monitoring | Prometheus scrapes metrics. Datadog and New Relic offer managed telemetry and APM. Sentry specializes in application error and performance workflows. Use the same service-level indicator and compare how each routes incidents. |
| IaC | Terraform and OpenTofu read declarative modules and maintain state. AWS CDK synthesizes CloudFormation. Study Google Cloud Deployment Manager as a legacy system and Infrastructure Manager for Terraform workflows. Compare configuration, state, access, drift, and migration. |

The [CI configuration](../../.github/workflows/labs.yml) runs the same executable checks you can run locally. In GitLab CI, give a job a Python image and list the test command under `script`. In CircleCI, define a job with an executor and a `run` step. In Argo CD, point an application at a repo path and choose a destination namespace. Validate the generated manifests, and keep deployment environments explicit.

```promql
retail_batch_age_seconds{job="retail"} > 600
```

That expression is based on a processing freshness objective. Use the same threshold and source definition in another monitoring system before comparing alerts.

## Serving activation and ML

| Tool | Where to practice |
| --- | --- |
| Power BI | Semantic model, DAX measures, import or DirectQuery, refresh and role security |
| Tableau | Published data sources, visual exploration, calculations, and filter behavior |
| Looker | LookML dimensions and measures, joins, access, and shared definitions |
| Streamlit | Python serving queries and an interactive dashboard over the lab data |
| Census and Hightouch | Warehouse query to downstream ID mapping, sync cadence, and reconciliation |
| Segment | Event collection, destination routing, and identity-driven workflows |
| MLflow | Training run parameters, metrics, artifact persistence, and model versions |

Represent a line-grain sales model in Power BI with a DAX measure such as `Gross Sales USD = DIVIDE(SUM(FactOrderLine[sales_cents]), 100)` for a view already filtered to completed orders. In Tableau, sum the same filtered amount and keep the grain visible. In Looker, model `sales_cents` as a summed measure with the same status filter. Recompute distinct completed orders in the active filter context. Use the local [activation code](../../project/serving.py) to exercise identity and removal before choosing a managed destination.
