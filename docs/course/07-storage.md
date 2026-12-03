# Weeks 7 to 12 Models Storage and Cloud

[Course home](../../project/README.md) · [Weeks 1 to 6](01-foundations.md) · [Weeks 13 to 18](13-processing.md)

Seed the shared workspace once.

```text
python -m project --work .lab/retail demo
```

## Week 7 Dimensional modeling and slowly changing dimensions

Define the fact grain before choosing dimensions and measures. An order line has an additive line amount. An order count is distinct at order grain, so it cannot be summed across product categories. A conformed dimension gives multiple facts one common interpretation of a key. A natural key comes from the source. A surrogate key identifies a warehouse dimension row and can distinguish two versions of one customer.

In a star schema, the fact joins directly to dimensions. A snowflake normalizes some dimensions. Splitting category into a separate table can centralize its attributes at the cost of another join. A type 1 dimension change replaces an attribute. A type 2 change closes the old validity interval and inserts a new row. Joining an old fact to the current customer row silently rewrites history.

```text
python -m project --work .lab/retail warehouse
```

The [warehouse code](../../project/warehouse.py) uses a half-open interval `valid_from <= ordered_at < valid_to`, with an open end for the current version. C1 contributes 3,000 cents to Bangkok on January 1 and 1,500 to Chiang Mai on January 2. C2 contributes 1,750 cents to Phuket on January 2. The lab rebuilds surrogate keys deterministically from its full snapshot. A persistent warehouse should keep keys stable as new history arrives.

Try this overlap check against the warehouse database. It should return zero rows.

```sql
SELECT a.customer_id, a.valid_from, b.valid_from
FROM dim_customer AS a
JOIN dim_customer AS b
  ON a.customer_id = b.customer_id AND a.valid_from < b.valid_from
WHERE a.valid_to IS NULL OR a.valid_to > b.valid_from;
```

**Practice.** Draw a star and a snowflake that represent the same business grain. Explain how a late order would find the historical customer. Choose how to handle a late dimension, such as holding the fact for retry or assigning a controlled unknown dimension and later restating it.

## Week 8 dbt and incremental transformations

Declare raw relations with `source`, express model dependencies with `ref`, and use macros to generate repeated SQL. A materialization controls how a model exists in the database. Views defer work to query time, tables compute on build, and incremental tables update selected rows. Tests typically return the rows that violate an expectation.

Run the [dbt project](../../project/transform/dbt_project.yml) against the optional PostgreSQL service.

```text
docker compose up -d --wait postgres
docker compose exec -T postgres psql -U retail -d retail -v ON_ERROR_STOP=1 -f /lessons/init.sql
python -m pip install "dbt-core>=1.10,<2" "dbt-postgres>=1.9,<2"
dbt debug --project-dir project/transform --profiles-dir project/transform
dbt build --project-dir project/transform --profiles-dir project/transform
dbt build --project-dir project/transform --profiles-dir project/transform --vars '{"reprocess_from":"2025-01-02"}'
dbt docs generate --project-dir project/transform --profiles-dir project/transform
docker compose exec -T postgres psql -U retail -d retail -c "select * from retail_dbt.daily_sales order by order_date"
```

Expect the 3,000 and 3,250 cent totals. Follow the SQL from the orders and items sources through staging, `fct_order_lines`, and the daily view. The incremental key identifies a line. The optional date threshold lets you replay a known correction window. The predicate is a lab parameter supplied by the operator. Existing keys whose source rows were hard-deleted need a delete strategy or a full refresh. A reconciliation test compares source and target at reporting grain.

**Practice.** Back up the fixture value for O4 line 2, update it from 500 to 600 in the local database, and rerun the January 2 incremental window. Expect 3,350 cents on January 2 and 3,000 on January 1. Compare with `dbt build --full-refresh` using the same project and profile options, then restore the fixture. Explain how source freshness differs from a model uniqueness test. For a type 2 tracking exercise, model a snapshot keyed by customer ID with an update timestamp.

## Week 9 Files object storage and query plans

CSV stores text and requires type and escaping conventions. JSON Lines allows one nested message per line. Avro encodes records with a writer schema and supports a reader schema for evolution. Parquet groups column values within row groups, so projection and statistics can reduce reads. Choose compression, file size, and partition keys from query behavior. Thousands of tiny files can consume listing and scheduling time.

Object storage exposes buckets and object keys. A key prefix can represent a partition. Publish related objects with an explicit manifest or table format so readers know which objects belong to a complete data version. Retention policies and storage classes affect cost and access behavior.

```text
python -m pip install duckdb pyarrow
python -m project.integrations.parquet_lab --output .lab/formats --repeat 1000
python -m project.integrations.parquet_lab --output .lab/formats-larger --repeat 10000
```

The [format lab](../../project/integrations/parquet_lab.py) writes equivalent input and filters one of two dates. At 1,000 repeats, both formats should give 3,000 rows per product on the selected day. The Parquet plan should show a filter on the date partition, and its schema evolution example should find one row with the new channel field. Timings depend on file size, caching, and the machine. Record both byte counts and the plans.

**Practice.** Change the query to select all dates and compare the plan. Add a Parquet file with the product column stored as a numeric type and write an explicit compatibility test. Classify raw, validated, rejected, and temporary output by access and retention.

## Week 10 Warehouses lakes table formats and ownership

A warehouse manages analytical tables and compute for query workloads. A mart packages one subject area. A lake keeps files in shared storage. A lakehouse adds managed table semantics over file storage. A file format describes records within one file. A table format tracks which files belong to a table version, supports consistent reads, and coordinates writes.

```text
python -m pip install deltalake pyarrow
python -m project.integrations.delta_lab .lab/delta-01
```

The [Delta lab](../../project/integrations/delta_lab.py) writes P1 in version 0, then appends P2 in version 1. Query both versions and inspect `_delta_log`. For another run, choose a new table path. A Delta transaction log, Iceberg snapshot metadata, and Hudi timeline each support reasoning about file versions. Compaction consolidates small files. Retaining old versions trades storage for rollback and time travel.

For a warehouse-first design, load validated rows to BigQuery, Snowflake, or Redshift and serve marts there. For a lakehouse-first design, store validated files and table metadata before attaching distributed compute or a SQL engine. Databricks commonly uses Delta Lake. Snowflake also supports lakehouse patterns. Onehouse is a managed lakehouse option. The [tool comparison](tools.md#analytical-platforms-and-architectures) explains what to evaluate.

Data mesh organizes ownership around domains and data products. Data fabric emphasizes integrated metadata and access across systems. A data hub centralizes exchange. Metadata-first design makes ownership, schemas, and lineage part of publication. Serverless systems shift infrastructure management to the provider, while query and execution patterns still determine cost and latency.

**Practice.** Draw where a late correction lands for each architecture and mark the atomic publish boundary. Decide when consumers should see corrections. Compare service ownership, metadata interoperability, retention, and cost for one workload.

## Week 11 NoSQL and access patterns

Choose a data model from its access pattern. Documents group fields read together. A wide-column store organizes reads by partition and range keys. Graph databases traverse relationships. Key-value stores serve exact lookups with predictable keys, and caches often trade data freshness for latency. A search index uses text analysis and inverted indexes. Treat its indexing delay as part of freshness.

```text
python -m project cache
docker compose --profile storage up -d redis
docker compose exec -T redis redis-cli SET product:P1 1250 EX 30
docker compose exec -T redis redis-cli GET product:P1
docker compose exec -T redis redis-cli TTL product:P1
docker compose exec -T redis redis-cli DEL product:P1
docker compose exec -T redis redis-cli GET product:P1
docker compose stop redis
```

The Python simulation produces 1,250 on first access, serves the cached 1,250 after a source update, and returns 1,500 after TTL expiry. In Redis, the key is absent after deletion or expiry. Use PostgreSQL for orders that need cross-table constraints and atomic updates. Use the [database comparisons](tools.md#nosql-families) to select a different store for product search, a click-event range, or product recommendations.

**Practice.** Sketch a wide-column lookup by `(shop_id, event_day)` and identify how one large shop could skew load. Add a cache invalidation operation to the Python example and compare TTL-only freshness with versioned updates.

## Week 12 Cloud architecture and cost

An availability zone is a failure boundary within a region. A virtual network controls traffic boundaries. IAM scopes which identity can perform a specific action. Object storage retains the raw data, managed SQL holds transactions, and cloud processing runs scheduled transforms. A cloud failure path should identify how to resume the last complete publication. Managed services may remove cluster maintenance while introducing provider-specific limits.

| Function | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| Virtual machines | EC2 | Azure Virtual Machines | Compute Engine |
| Object storage | S3 | Blob Storage | Cloud Storage |
| Managed relational | Amazon RDS | Azure SQL Database | Cloud SQL |
| Data integration or processing | Glue | Data Factory | Dataflow |
| Analytics | Redshift | Synapse Analytics or Fabric Warehouse | BigQuery |

These services group by design role. For example, Data Factory can orchestrate data movement while Dataflow runs Beam processing jobs. Evaluate who owns schedules, state, and transformations on each platform.

```text
python -m project.integrations.cloud_estimate --storage-gib 50 --storage-per-gib 0.03 --scan-tib 1.5 --scan-per-tib 6 --compute-hours 10 --compute-per-hour 0.2 --egress-gib 5 --egress-per-gib 0.1
```

The sample uses illustrative unit prices and totals 13.00 in one currency. Replace them with prices for your services and region. Record units carefully, including GiB versus GB and the basis of warehouse scanning. Add requests, logs and retained versions to the estimate where they are charged. The [AWS Terraform example](../../project/infra/aws/main.tf) describes a private encrypted bucket and a reader policy restricted to the validated prefix. Use it with the IaC lesson.

**Practice.** Draw an AWS batch design with source DB, pipeline role, raw and curated buckets or prefixes, transforms, warehouse, and access for a BI identity. Map the same constraints to Azure and Google Cloud. Document the effect of a worker or zone failure and how to remove the lab resources after a deployment. [AWS Architecture Center](https://aws.amazon.com/architecture/) · [Azure Architecture Center](https://learn.microsoft.com/azure/architecture/) · [Google Cloud Architecture Center](https://docs.cloud.google.com/architecture)
