# Weeks 7 to 12 Storage and Modeling

[Worked lessons and code](course/07-storage.md) · [Learning plan](learning-plan.md) · [Week 6](01-06-foundations.md#week-6-batch-etl) · [Weeks 13 to 18](13-18-orchestration-and-streaming.md)

Reuse the week 6 batch inputs. By week 12, you should have a dimensional model with reproducible metrics, a small Parquet lake, and a design that maps the same workload to three cloud providers.

## Week 7 Dimensional modeling and warehousing

**Learn.** Define fact grain, dimensions, surrogate and natural keys, conformed dimensions, and measures. Compare star and snowflake schemas, normalized operational schemas, and dimensional reporting models. Study slowly changing dimensions (SCD) types 1 and 2, time-based joins, late-arriving dimensions, and warehouse staging, core, and mart layers.

**Build.**

1. Model `fact_order_line` at order-line grain and dimensions for customer, product, and date. Track customer attribute changes with SCD type 2 and apply a type 1 correction to a product attribute.
2. Build daily sales and completed-order queries. Use an effective-date join to choose the customer version for each fact and define how missing dimension values are handled.
3. Sketch a snowflake variant for product categories and compare query complexity, update behavior, and integrity.

**Save.** Put model SQL and an ER diagram in `project/warehouse/`. Document grain, keys, and metric definitions.

**Check.** Historical and new orders join to the correct customer versions. Effective intervals for the same customer never overlap. Mart totals equal the independent week 6 query.

## Week 8 dbt and transformation quality

**Learn.** Use sources, `ref`, staging and mart models, macros, materializations, incremental models, snapshots, tests, source freshness, and generated documentation. Explain how an incremental unique key and a late correction affect correctness.

**Build.**

1. Convert the warehouse SQL into a dbt project using the PostgreSQL adapter. Use source declarations, explicit column types, and staging and mart models.
2. Add uniqueness, non-null, relationship, and accepted-value tests. Add a reconciliation test and a fixture with a late update.
3. Select an incremental strategy supported by the chosen adapter. Compare incremental results against a full rebuild from the same inputs. Generate dbt documentation.

**Save.** Put the models, tests, source declarations, and example profile instructions in `project/transform/`.

**Check.** A clean build passes. A deliberately broken key fails the intended test. Incremental and full builds agree on fixture keys, counts, and totals.

## Week 9 Files and object storage

**Learn.** Compare CSV, JSON Lines, Avro, and Parquet by schema, row versus column access, compression, and compatibility. Study file size, partition pruning, predicate pushdown, schema evolution, object keys, storage classes, and lifecycle policies. Distinguish a file format from a table format.

**Build.**

1. Write equivalent CSV and Parquet data for two dates and query both with DuckDB. Partition Parquet by UTC event date. Keep equivalent input and query predicates for the benchmark.
2. Measure file bytes and filtered query behavior. Record the query plan and disclose dataset size and conditions. Test a compatible column addition and a rejected type change.
3. Define raw, validated, and rejected prefixes and test the layout locally. Optionally repeat the exercise with an S3-compatible local service.

**Save.** Add scripts and the schema-evolution example under `project/lake/`. Record benchmark results in `project/notes/week-09.md`.

**Check.** Matching queries yield identical results. You can identify which date partitions the engine scans and explain when adding partitions would hurt.

## Week 10 Warehouse lakehouse and data architectures

**Learn.** Compare a warehouse, subject-area mart, data lake, and lakehouse. Study transaction logs or metadata, snapshots, schema evolution, and compaction using Delta Lake as the main example. Compare Apache Iceberg and Apache Hudi briefly. Compare BigQuery, Snowflake, and Amazon Redshift for warehouse workloads, and Databricks with Delta Lake, Snowflake lakehouse options, and Onehouse for lakehouse use cases. Study domain ownership in data mesh, integration in data fabric, central sharing through a data hub, metadata-first designs, and serverless trade-offs.

**Build.**

1. Draw a warehouse-first and lakehouse-first design from the same sources. Include owners, storage boundaries, compute, catalog, serving, and failure recovery.
2. Choose one table format for a local snapshot or schema evolution exercise. Write two versions and query the earlier one. If local runtime capacity is limited, revisit the hands-on exercise when Spark is set up in week 15 and trace the metadata operations on paper here.
3. Write an architecture decision record for the store. Compare the options on latency, backfill complexity, governance, portability, and cost drivers.

**Save.** Add both designs and the decision record under `project/architecture/` and any snapshot script under `project/lake/`.

**Check.** Trace a correction from source to mart, state what makes each write atomic in your design, and show evidence of the snapshot exercise by the end of week 15 if deferred.

## Week 11 NoSQL and access patterns

**Learn.** Compare document stores and search (MongoDB, CouchDB, Azure Cosmos DB document APIs, Elasticsearch), wide-column stores (Cassandra, Bigtable, HBase), graphs (Neo4j, Amazon Neptune), and key-value or cache workloads (Redis, Memcached, DynamoDB). Learn partition-key design, hot keys, consistency, secondary indexes, TTL, and denormalization. Distinguish a wide-column operational store from a columnar analytics engine.

**Build.**

1. List the shop's lookup, search, relationship, and analytical queries. Pick one local NoSQL tool, such as Redis for a reproducible product cache or MongoDB for document lookup. Implement one access pattern and document how the entry is refreshed or expires.
2. Model the same workload in a second database family on paper. Show which read requires an index, how an update propagates, and how a popular key might overload a partition.

**Save.** Add a sample query or script and decision matrix under `project/storage/`.

**Check.** Show the intended access pattern, behavior after eviction or a stale write, and a reason to use PostgreSQL for a transactional workload.

## Week 12 Cloud computing and provider mapping

**Learn.** Study regions and availability zones, virtual networks and private endpoints, IAM, managed services, compute scheduling, object storage, serverless execution, logging, and cost drivers such as storage, scans, compute, requests, and egress.

| Capability | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| Virtual machines | EC2 | Azure Virtual Machines | Compute Engine |
| Object storage | S3 | Azure Blob Storage | Cloud Storage |
| Managed SQL | Amazon RDS | Azure SQL Database | Cloud SQL |
| Managed data integration or processing | AWS Glue | Azure Data Factory | Dataflow |
| Warehouse study | Amazon Redshift | Map the same workload to an Azure warehouse service | BigQuery |

The processing row groups services by broad purpose. Identify what runs your transforms, what schedules them, and which execution model each provider uses.

**Build.**

1. Draft an AWS design covering ingestion, object storage, transforms, warehouse loading, and monitoring. Map it to Azure and Google Cloud. Draw network boundaries, IAM roles, and the data path.
2. Choose region, volume, run frequency, and query assumptions. Estimate recurring costs using official pricing pages for the services you select. Include cleanup and retention.
3. Keep the required demonstration local. Optionally deploy a small lab after you define a budget, choose temporary credentials, and record teardown.

**Save.** Add a provider comparison and cost worksheet under `project/cloud/`.

**Check.** Every component has an owner and a mapped service or documented design change. The estimate states its inputs, and the design explains what fails if a worker or zone goes away.

## Reading

- Dimensional modeling and querying. [Kimball dimensional modeling techniques](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) · [dbt documentation](https://docs.getdbt.com/) · [DuckDB documentation](https://duckdb.org/docs/)
- Files, table formats, and databases. [Apache Parquet](https://parquet.apache.org/docs/) · [Delta Lake](https://docs.delta.io/) · [Redis](https://redis.io/docs/latest/) · [MongoDB](https://www.mongodb.com/docs/)
- Cloud designs. [AWS Architecture Center](https://aws.amazon.com/architecture/) · [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) · [Google Cloud Architecture Center](https://docs.cloud.google.com/architecture)
