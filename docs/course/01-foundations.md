# Weeks 1 to 6 Foundations and Batch ETL

[Course home](../../project/README.md) · [Weeks 7 to 12](07-storage.md)

Run the commands from the repository root. Use a separate `--work` directory when you want to repeat an exercise from empty state.

## Week 1 The role and development tools

A producer defines and emits records, an engineer makes records reliable and accessible, an analyst interprets the resulting metrics, and a data scientist builds statistical or predictive models. These roles usually share responsibility for metric definitions. In this shop, the order service owns the meaning of `completed`, the pipeline owns correct delivery and reconciliation, and a dashboard owner makes the calculation and data date visible.

```mermaid
flowchart LR
    A[Order system] --> B[Raw dated extract]
    C[Product API] --> B
    B --> D[Validation and warehouse]
    D --> E[Daily sales mart]
    E --> F[Dashboard]
    B --> G[Rejected rows]
```

A shell runs commands with environment variables and a working directory. A pipe connects one program's output to another program's input. Redirecting writes output to a file, while the exit code tells the caller whether the program succeeded. File permissions govern who can read, write, and execute. A process can listen on a TCP port. DNS resolves a hostname, TCP provides a connection, and HTTP defines application requests and responses. HTTPS adds TLS encryption and server authentication.

```powershell
git status --short
git log -3 --oneline
python --version
Get-Content project/fixtures/order_lines.csv | Select-Object -Skip 1 | Measure-Object -Line
Select-String -Path project/fixtures/order_lines.csv -Pattern 'cancelled'
```

```bash
pwd
ls -l project/fixtures
tail -n +2 project/fixtures/order_lines.csv | wc -l
grep cancelled project/fixtures/order_lines.csv
grep missing project/fixtures/order_lines.csv
echo "$?"
```

Expect eight data rows, one line with the cancelled order, and exit code 1 from the second `grep` because no line matches. Change into a fixture directory or point Python at it explicitly.

```text
python -m http.server 8000 --bind 127.0.0.1 --directory project/fixtures
```

From a second shell, use `curl -i http://127.0.0.1:8000/products.csv` and then request `/missing.csv`. On Windows, use `curl.exe` if PowerShell aliases `curl`. Expect 200 and 404. Stop the server with Ctrl+C. A repeat request fails before an HTTP response because the listener is gone.

**Practice.** Create a practice branch with `git switch -c learning/week-01`. Add your notes, inspect `git diff` and `git diff --cached` before and after staging, and commit a concise change. Explain which system owns a wrong order status and which owner fixes an old dashboard. Choose batch if a daily report satisfies the requirement. Explain what latency or recovery target would warrant streaming.

## Week 2 Python collections and tabular data

An iterator exposes one value at a time. A generator yields values lazily. A context manager closes the file on normal exit and on exceptions. Functions isolate the business rule from file and CLI concerns. Type hints describe interfaces, while validation checks actual input at runtime.

The [event parser](../../project/events.py) uses a dictionary for fields and a set for previously accepted event IDs. A set typically gives constant-time membership, with memory proportional to the number of distinct IDs. A list search scans elements, so membership may take linear time. A stack is last-in-first-out, a queue is first-in-first-out, and a tree organizes hierarchical lookup. Sorting generally takes order `n log n` comparisons. Distributed sort also requires moving data between partitions.

CSV suits flat rows and needs agreed types. JSON Lines gives each line a separate object and handles nesting. Parse an offset-aware timestamp before converting to UTC. Use decimal arithmetic or integer cents for currency. Compare `Decimal("0.1") + Decimal("0.2")` to binary floating point when you need to see the difference.

```text
python -m project profile
python -m unittest discover -s project/tests -p test_course.py -v
python -m pip install pandas
python -m project.integrations.pandas_profile
```

Expect six valid unique views, a duplicate on line 4, and invalid JSON on line 6. This parser retains the accepted records for the teaching report. A large ingestion job can yield accepted records and write batches to a durable sink. pandas holds the fixture in memory, converts the event time to UTC, then checks that the product lookup is many-to-one. Expect three views for each category and zero missing lookups.

Python fits orchestration and analytics libraries. Java is common in JVM services and Kafka client ecosystems. Scala gives direct access to Spark's JVM APIs. Go fits lightweight concurrent services and deployable binaries. The data contract stays the same if the producer language changes. The [tool and design comparisons](tools.md#programming-languages) include a small aggregation in each language.

**Practice.** Change a copy of an event to omit `event_time` and run `profile_events(Path("..."))`. Add an event with a new product ID and reproduce the left-join mismatch. Use `timeit` to compare `needle in sequence` using the same 1,000 and 100,000 distinct IDs as a list and set. Build the collections outside the timed statement.

## Week 3 SQL query construction

Table grain is what one row represents. The order table has one row per order. The order-item table has one row per `(order_id, line_number)`. Joining them multiplies the order row by its number of items. `COUNT(*)` counts joined rows, `COUNT(order_id)` counts non-null values, and `COUNT(DISTINCT order_id)` counts unique orders.

```text
python -m project --work .lab/sql sql
```

Read the [schema](../../project/sql/schema.sql), [seed](../../project/sql/seed.sql), and [query pack](../../project/sql/queries.sql) in that order. The output shows six joined rows and four unique orders. C3 has zero orders because the query preserves the customer with a left join and counts the nullable order key. A `WHERE o.status = 'completed'` after that left join drops the null row. Put the condition on the join when you want to retain customers without completed orders.

A common table expression names an intermediate relation. `ROW_NUMBER()` keeps grain until you filter the ranks. The examples break timestamp ties with the order ID. The running total uses a date spine so its row frame can represent calendar days. Expect 6,250 cents by January 3, including a zero on January 3.

```sql
SELECT customer_id FROM customers
EXCEPT
SELECT customer_id FROM orders;
```

This returns C3. Try `UNION ALL` with two selects for C3 and compare it with `UNION`. Also compare `NULL = NULL` with `NULL IS NULL`. SQL conditions use three-valued logic, so a test for null requires the latter form.

**Practice.** Write the average order value by day. Aggregate line values to order grain first, then average across completed orders. Expect 3,000 cents on January 1 and 1,625 cents on January 2. Write a query that flags any order joined to an unknown product.

## Week 4 Transactions indexes and database design

Normalization places a fact with the key that determines it. A customer's city depends on the customer key, and a product category depends on the product key. Capturing either in every line creates update anomalies. A foreign key protects references, a primary key identifies the row, and a check constraint protects a rule such as positive quantity.

ACID covers atomicity of a unit of work, consistency with constraints, isolation between concurrent transactions, and durability after commit. PostgreSQL uses MVCC row versions for transaction visibility. An index trades storage and write cost for a faster path to suitable reads. Scan choice depends on selectivity, available indexes, and table statistics.

```text
python -m project --work .lab/sql database
docker compose up -d --wait postgres
docker compose exec -T postgres psql -U retail -d retail -v ON_ERROR_STOP=1 -f /lessons/init.sql
docker compose exec -T postgres psql -U retail -d retail -v ON_ERROR_STOP=1 -f /lessons/check_postgres.sql
docker compose exec postgres psql -U retail -d retail
```

The SQLite probe demonstrates indexed lookup, rollback after an invalid item, and restoring the four-order snapshot. Use PostgreSQL for the concurrency exercise. At one `psql` prompt run the following.

```sql
BEGIN;
UPDATE retail_source.customers SET city = 'New City' WHERE customer_id = 'C1';
```

In a second session read C1, then run a competing update with `SET lock_timeout = '1s';`. The read sees the committed value and the update times out while the first transaction holds the row lock. Run `ROLLBACK;` in the first prompt. Inspect `EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM retail_source.orders WHERE customer_id = 'C1';`. It can choose a sequential scan on this small table. Run the backup using local fixture data.

```text
docker compose exec -T postgres pg_dump -U retail -d retail -F c -f /tmp/retail-lab.dump
docker compose exec -T postgres createdb -U retail retail_restore
docker compose exec -T postgres pg_restore -U retail -d retail_restore /tmp/retail-lab.dump
docker compose exec -T postgres psql -U retail -d retail_restore -c "select count(*) from retail_source.orders"
```

Expect four orders in the newly named restore database. OLTP optimizes short operational reads and writes. OLAP favors scans and aggregates. Vertical scaling increases one node's resources. Horizontal scaling adds nodes and brings distribution costs. A replicated system facing a network partition must decide whether to preserve consistent responses or keep each reachable node available for the operation. Compare relational systems in the [tool and design comparisons](tools.md#relational-databases).

**Practice.** Draw the order ER diagram and explain what would change if one product could belong to multiple categories. Populate a larger synthetic table and compare a narrow customer/time filter with a broad scan.

## Week 5 Source contracts HTTP and snapshots

Operational tables expose current rows and sometimes logs. APIs expose an agreed contract and pages. Logs record operational events, mobile apps may deliver buffered events, and sensors can emit periodic or out-of-order observations. Choose a stable event or business key. Define volume, arrival latency, authentication, schema version, collection purpose, and retention with the source owner.

```text
python -m project --work .lab/ingest catalog
python -m project --work .lab/http catalog --http
python -m project --work .lab/ingest extract 2025-01-01
```

The first command runs the same pagination client against in-process fixture responses. The second starts a loopback server. In both, a 503 and a 429 exercise bounded retries before the first successful page. Inspect [the client](../../project/ingest.py) for per-request timeout, exponential backoff, and a pagination-cycle guard. Expected output is P1 and P2 once each. The manifest for January 1 lists four raw rows and a SHA-256 digest. The catalog is stored under `raw/products.json` for batch and warehouse lookups.

To extract the same valid inputs from PostgreSQL, start and seed it as in week 4 and run the [adapter](../../project/integrations/postgres_extract.py).

```text
python -m pip install "psycopg[binary]"
python -m project.integrations.postgres_extract --work .lab/postgres
python -m project --work .lab/postgres publish 2025-01-01
```

The PostgreSQL snapshot supplies three valid order-item rows for each date. The raw CSV fixture adds deliberately bad and duplicate rows. Incremental extraction needs a cursor with stable ordering. With only `updated_at`, a page that ends halfway through multiple records sharing a timestamp can skip rows. The [compound cursor](../../project/ingest.py) orders by `(updated_at, product_id)`. Use an exclusive frozen upper bound and commit the cursor after persisting data. A transaction that commits late can still fall behind an update-time cursor, so use an overlap with deduplication or log-based CDC when required.

**Practice.** Run `test_pagination_and_compound_cursor` in the test file, then add a terminal 404 or an exhausted retry test. Explain the difference between event and ingestion time using `e3` in the fixture. Design a schema evolution policy for adding an optional mobile channel.

## Week 6 Repeatable batch ETL

Extract publishes immutable content and a manifest. Transform verifies the manifest, checks types and references, and separates accepted, duplicate, and rejected rows. Load replaces one UTC date in a database transaction. ETL transforms before its analytical load. ELT loads first and transforms within the target platform, as dbt does in week 8.

```text
python -m project --work .lab/batch catalog
python -m project --work .lab/batch extract 2025-01-01
python -m project --work .lab/batch publish 2025-01-01
python -m project --work .lab/batch publish 2025-01-01
python -m project --work .lab/batch extract 2025-01-02
python -m project --work .lab/batch publish 2025-01-02
python -m project --work .lab/batch publish 2025-01-02 --fail
python -m project --work .lab/batch reconcile 2025-01-02
python -m project --work .lab/batch sales
```

The `--fail` command intentionally exits nonzero. Run the remaining commands afterward. The first day publishes three valid lines, one duplicate, one completed order, and 3,000 cents. The second day publishes three valid lines, one reject, two completed orders, and 3,250 cents. The failed retry preserves both days. The [loader](../../project/batch.py) records successful counts in the same transaction as output and records a failure after rollback.

A Docker image contains the packaged runtime and files. A container runs an image. A volume keeps data across containers. Ports expose services, and Compose describes related containers, their network, and volumes. Start the named database service independently or run the bundled Python image.

```text
docker compose --profile batch run --rm demo
```

**Practice.** Reconcile raw rows with accepted, duplicate, and rejected counts. Change a copy of the input's duplicate price so the duplicate payload conflicts. Test a corrected partition and compare each date before and after publishing. Explain when an upsert preserves the intended state and when replacement is needed to propagate source deletions.
