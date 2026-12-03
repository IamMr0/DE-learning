# Weeks 19 to 24 Reliability Security and Governance

[Course home](../../project/README.md) · [Weeks 13 to 18](13-processing.md) · [Weeks 25 to 28](25-serving.md)

## Week 19 Testing CI/CD and experiments

A unit test isolates a rule, such as rejecting an invalid price. An integration test exercises a component boundary, such as real database constraints. End-to-end tests trace a fixture to a published result. Functional testing verifies a user-facing behavior, while smoke tests quickly establish that an environment starts and performs a basic task. Load tests measure behavior under defined volume and concurrency.

```text
python -m unittest discover -s project/tests -v
python -m project --work .lab/smoke demo
python -m project.integrations.load_probe 100
python -m project.integrations.load_probe 10000
python -m project experiment
```

Read the [test suite](../../project/tests/test_course.py). Find a pure predicate, a SQLite transaction, and a complete pipeline run. The [load probe](../../project/integrations/load_probe.py) validates totals independently before reporting throughput. Both sizes should accept every row and publish 2,500 cents per row. Record your machine, row count, query mix, and whether caching affected timing.

CI runs automated checks after a change. CD promotes a versioned artifact to an environment, and rollback returns to a prior approved version. The [GitHub Actions workflow](../../.github/workflows/labs.yml) runs Python tests, starts PostgreSQL, checks access controls, and runs full and incremental dbt builds. GitLab CI and CircleCI can run the same commands. Argo CD reconciles Kubernetes desired state from Git after the artifact exists. Pin the deployed image by digest when you need a precise rollback.

A/B experiments assign units to variants and measure exposure and outcomes. Stable assignment prevents one customer from changing variant halfway through. The example reports two unique A exposures, one unique B exposure, one duplicate, and one conflict. Check sample-ratio mismatch against the expected assignment before estimating an effect. A three-person fixture tests logic, and effect estimates require a properly designed experiment.

**Practice.** Introduce a corrupted manifest and observe which test detects it. Write a separate performance expectation tied to one workload, and compare the two load sizes. Write a rollback checklist covering image, schema, and historical data compatibility.

## Week 20 Infrastructure as code

Declarative configuration specifies desired state. Imperative code describes the steps to reach it. An IaC tool compares configuration and recorded state with actual resources, then plans changes. Reusable modules encapsulate variables and outputs. State identifies managed resources and may hold sensitive values. Isolate dev and production state. Use a locking-capable backend when multiple people can apply the same infrastructure.

Install Terraform or OpenTofu. Use `tofu` in place of `terraform` for the local configuration if using OpenTofu.

```text
terraform -chdir=project/infra init
terraform -chdir=project/infra validate
terraform -chdir=project/infra plan
terraform -chdir=project/infra apply
terraform -chdir=project/infra plan -detailed-exitcode
```

The [local module](../../project/infra/main.tf) creates `.lab/infra/dev.json`. The second plan reports no changes and exits 0. Edit that generated file to demonstrate drift. The subsequent plan should show a repair and return 2 with `-detailed-exitcode`. Restore the desired state with another apply, then use `terraform -chdir=project/infra destroy` to remove the lab resource. Run a second environment with a separate Terraform state or workspace.

Read the [AWS configuration](../../project/infra/aws/main.tf) and explain how the bucket limits public access and how the generated policy limits reads to `validated/*`. An AWS plan requires your own configured disposable environment. AWS CDK synthesizes infrastructure from program code into CloudFormation. Google Cloud's Deployment Manager is legacy, and Infrastructure Manager uses Terraform. [Deployment Manager migration](https://docs.cloud.google.com/deployment-manager/docs/deprecations) · [Google Cloud Infrastructure Manager](https://docs.cloud.google.com/infrastructure-manager/docs/overview)

**Practice.** Add an environment tag and describe how you would move the workflow from local to shared state. Explain what a second apply should do, and how resource replacement affects data already stored in a bucket.

## Week 21 Observability freshness and incident response

Logs describe individual runs, metrics summarize time series, and traces link steps across systems. A service-level indicator measures an outcome, and an objective sets the threshold. Processing freshness is elapsed time since successful work for a selected partition. Source freshness is elapsed time since new source data arrived. Serving freshness depends on whether consumers can see published output.

```text
python -m project --work .lab/ops demo
python -m project --work .lab/ops health 2025-01-02
python -m project --work .lab/ops health 2025-01-02 --now 2099-01-01T00:00:00Z
python -m project --work .lab/ops publish 2025-01-02 --fail
python -m project --work .lab/ops metrics 2025-01-02
python -m project --work .lab/ops publish 2025-01-02
```

The future clock causes `stale: true` without waiting. The failed run returns nonzero and increments the failed count while the prior publication remains readable. Use the run ID, logical date, counts, and timestamps to locate the affected partition, then rerun and verify totals. Alert on missing success and on the exporter itself. Avoid using a run ID as a metrics label because its cardinality grows with each run.

```text
docker compose --profile batch run --rm demo
docker compose --profile monitoring up -d --build prometheus
```

In Prometheus at `http://127.0.0.1:9090`, query `retail_batch_age_seconds` and `retail_batch_runs_total`. The [rules](../../project/observability/alerts.yml) alert when the threshold remains breached or the exporter is down. Stop the monitoring containers with `docker compose stop prometheus metrics`. Prometheus scrapes time series. Datadog and New Relic collect telemetry and support APM workflows. Sentry emphasizes error and performance investigation. Workflows can send the same structured event to more than one backend.

**Practice.** Simulate a missing partition and write a runbook with the symptom, suspected source, diagnosis command, rerun, and reconciliation query. Add source arrival age as a separate metric.

## Week 22 Identity encryption and data protection

Authentication establishes who a caller is. Authorization establishes what the identity can do. Assign service identities and grant only the permissions those workloads require. Use separate roles for ingestion, transformation, and BI. Encrypt transport with TLS and storage with platform-managed or customer-managed keys. Plan key rotation, audit logging, and secret delivery outside the source tree.

```text
python -m project --work .lab/ops access gross_sales_cents
python -m project --work .lab/ops access customer_id
docker compose up -d --wait postgres
docker compose exec -T postgres psql -U retail -d retail -v ON_ERROR_STOP=1 -f /lessons/init.sql
docker compose exec -T postgres psql -U retail -d retail -v ON_ERROR_STOP=1 -f /lessons/access.sql
python -m pip install cryptography
python -m project.integrations.crypto_lab
```

The first command uses an application allowlist and the second intentionally raises `PermissionError`. The [PostgreSQL exercise](../../project/sql/access.sql) uses real roles and database grants. It reads the sales view, attempts raw access under the reader role, and checks denied writes. The [encryption example](../../project/integrations/crypto_lab.py) generates fixture-only keys in memory and demonstrates rotation with a maintained library.

Masking changes what a viewer sees. Tokenization replaces a value with a token that can be resolved under controlled access when the token system stores a mapping. HMAC pseudonymization gives a repeatable identifier while the key stays secret. Key changes alter those identifiers. Obfuscation can make data harder to read, and its protections depend on the technique. A pseudonymous identifier can still be linked with other data, so it still needs access policy and retention.

**Practice.** Draw the boundary between raw, validated, and serving access. Demonstrate which credentials authenticate each workload and which grants authorize it. Evaluate whether a deterministic token is necessary to join two datasets.

## Week 23 Contracts quality metadata and lineage

Governance gives datasets owners, policies, and decision processes. A catalog records metadata such as grain, keys, schema, classification, and consumers. Lineage records where data came from and how it transformed. Interoperability requires shared formats and semantics, such as UTC time and currency units. A data contract makes those expectations explicit and versioned.

```text
python -m project contract
python -m project --work .lab/ops reconcile 2025-01-02
```

The [event contract](../../project/governance/events-contract.json) identifies six string fields, restricted customer IDs, and a ten-minute freshness objective. In the raw fixture, line 4 repeats an event ID and line 6 fails parsing. The [lineage manifest](../../project/governance/lineage.json) maps the sales metric back to quantity, price, and status. Compare it with the dbt generated lineage from week 8. dbt gives model dependencies. Column-level lineage requires a record of source expressions or more detailed collection.

Completeness checks missing data. Uniqueness checks keys. Validity checks types and domains. Accuracy checks values against authoritative evidence. Consistency checks whether sources or computations agree. Timeliness checks age or arrival. Decide which failures block publication and which can be quarantined with an owner and retry.

**Practice.** Add an optional field to a copied fixture and verify old consumers still work. Change the type of `product_id` and confirm validation reports a boundary failure. Sketch an OpenLineage event with job, run, inputs, outputs, and state for one batch publication.

## Week 24 Privacy retention and downstream deletion

Trace each sensitive field through raw data, logs, models, backups, and exports. Minimize collection to what serves a stated purpose. Record retention, restore, and deletion behavior per dataset. Some designs delete directly and some use restricted retention and suppression on replay. Record who owns exceptional cases and which downstream systems need confirmation.

```text
python -m project --work .lab/privacy demo
python -m project --work .lab/privacy activate
python -m project --work .lab/privacy suppress C1 --request-id lesson-delete-1
python -m project --work .lab/privacy suppress C1 --request-id lesson-delete-1
python -m project --work .lab/privacy publish 2025-01-01
python -m project --work .lab/privacy activate
```

The [simulation](../../project/serving.py) starts with two CRM rows, deletes C1 from that destination, and persists a suppression marker. The same request returns the same audit count. The replay can re-create source-derived data, and the export still includes only C2 because the suppression table is consulted again. Extend the exercise with a retention matrix for raw snapshots, warehouse history, backups, and derived features. The mock intentionally isolates the destination deletion scenario so you can inspect these other layers separately.

Study GDPR for personal-data governance, ECPA for US electronic communications, and the EU AI Act for AI-system governance. For each case study, record what kind of data or system it concerns, which system records could support an evaluation, and which policy questions need review for the deployment's jurisdiction. [European Commission on GDPR](https://commission.europa.eu/law/law-topic/data-protection/legal-framework-eu-data-protection_en) · [GovInfo on ECPA](https://www.govinfo.gov/app/details/STATUTE-100/STATUTE-100-Pg1848) · [European Commission on the AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)

**Practice.** Draw deletion propagation across active tables, immutable exports, and backups. Simulate a restore to an earlier snapshot and describe when the audit ledger and suppression markers must be reapplied before reopening service.
