# Weeks 19 to 24 Reliability and Governance

[Worked lessons and code](course/19-operations.md) · [Learning plan](learning-plan.md) · [Weeks 13 to 18](13-18-orchestration-and-streaming.md) · [Weeks 25 to 28](25-28-serving-and-ml.md)

Use the existing batch and streaming jobs to test deployments, detect incidents, control access, and trace data from source to consumer.

## Week 19 Testing and CI/CD

**Learn.** Study unit, integration, end-to-end, functional, smoke, and load tests. Understand A/B testing as an experiment with assignment, exposure, and metric integrity. Learn continuous integration, artifact versioning, deployment promotion, rollback, and GitOps reconciliation. Compare GitHub Actions, GitLab CI, CircleCI, and Argo CD. Identify where Argo CD fits after an image is built.

**Build.**

1. Test a business rule in isolation, the database boundary with a real local database, and fixture-to-mart totals through a full run. Add a startup smoke check and a load check at two fixture sizes. Record throughput and runtime.
2. Add a GitHub Actions workflow that runs lint checks, unit tests, and a database integration test. Make a deliberately bad fixture fail before an artifact can be promoted. Document image tagging and rollback to a known version.
3. Check a synthetic A/B exposure dataset for stable assignment, duplicate exposures, and unexpected sample ratios before comparing outcomes.

**Save.** Put CI configuration in `.github/workflows/` and regression tests under `project/tests/`. Record where each check runs.

**Check.** CI fails on the broken fixture and passes after removal. The end-to-end result matches independent SQL. You can explain which A/B data defect invalidates an experiment.

## Week 20 Infrastructure as code

**Learn.** Compare declarative and imperative workflows. Study desired state, planning, idempotency, reusable modules, variables, outputs, remote state, locking, drift, and separate environment configuration. Compare Terraform, OpenTofu, and AWS CDK. Google Cloud Deployment Manager is a legacy topic. Read its migration guidance and map the exercise to Terraform-based Infrastructure Manager. [Google Cloud Deployment Manager deprecation](https://docs.cloud.google.com/deployment-manager/docs/deprecations) · [Infrastructure Manager overview](https://docs.cloud.google.com/infrastructure-manager/docs/overview)

**Build.**

1. Use Terraform or OpenTofu to declare a small local resource with a variable and output. Start with an isolated temp directory and a local provider. Run format, validate, plan, apply, and plan again. Change the resource outside the tool, observe drift, and destroy the lab resource.
2. Write a read-only design for a private cloud bucket and one scoped workload role. Model dev and prod values and document where their state, credentials, and approvals would live.

**Save.** Put configuration and run commands in `project/infra/`. Keep state and secret-bearing values out of Git.

**Check.** The second plan has no changes, the drift test explains the difference, and teardown removes the lab resource.

## Week 21 Monitoring and incident response

**Learn.** Use structured logs, metrics, and traces to connect an incident to a job run. Monitor duration, failure rate, volume, freshness, queue lag, and rejected records. Define service-level indicators, objectives, and actionable alerts. Compare Prometheus, Datadog, Sentry, and New Relic by what they collect and how they help investigate.

**Build.**

1. Emit a run ID, logical date, duration, processed rows, and rejected rows. Export freshness and failure metrics using a Prometheus-compatible endpoint, or write a local metrics fixture that Prometheus can scrape.
2. Pick one explicit freshness objective. Simulate a missing source partition and a failed load. Verify the expected alert or health signal and link it to a runbook for diagnosis and recovery.

**Save.** Put metric definitions, dashboard or query, alert rules, and incident notes in `project/observability/`.

**Check.** You can identify the impacted partition from the alert, trace it to the corresponding logs, and verify the objective recovers after a targeted rerun.

## Week 22 Data security and access control

**Learn.** Distinguish authentication from authorization. Study service identities, role-based access, least privilege, secret management, encryption at rest and in transit, and key rotation. Compare tokenization, masking, and data obfuscation. Understand how masking and tokenization affect joinability and which readers may reidentify records.

**Build.**

1. Define ingestion, transformation, BI reader, and operator identities. Use PostgreSQL roles and a restricted view to give BI readers only serving columns. Use synthetic identifiers for a masking or tokenization demonstration.
2. Verify access for each role. Document a secrets flow, the storage and transport encryption boundaries, key ownership, and audit events for the design.

**Save.** Put grant scripts, a role matrix, and the access test under `project/security/`.

**Check.** A BI reader can query sales metrics. A direct query on restricted raw data and a write to the mart both fail under that role. Output and logs omit restricted fixture fields.

## Week 23 Data governance quality and lineage

**Learn.** Define dataset owners and stewards, metadata, catalog entries, lineage, and interoperable schemas. Measure accuracy, completeness, validity, uniqueness, consistency, and timeliness. Learn how data contracts communicate grain, fields, compatibility, ownership, and expectations.

**Build.**

1. Define contracts for the event source, order facts, and daily sales mart. Add an owner, keys, timestamp semantics, classification, freshness, and rules for compatible changes. Use a versioned JSON or YAML contract for one source.
2. Trace `gross_sales` from source columns through the transform to the dashboard and identify downstream impact when a field changes. Generate dbt lineage or produce an OpenLineage example.
3. Add checks for volume, uniqueness, freshness, and reconciliation. Break a contract in a fixture and record who would act on the failure and how normal processing resumes.

**Save.** Put contracts and lineage under `project/governance/`.

**Check.** A reader can trace the metric to source tables and transformations. A bad change fails the intended check and identifies the owner and affected consumers.

## Week 24 Privacy and data lifecycle

**Learn.** Study data minimization, classification, retention, deletion, access records, and downstream copies. Read the roadmap's regulatory case studies on GDPR, the US Electronic Communications Privacy Act (ECPA), and the EU AI Act. For each, identify what question to take to the data owner or legal team and which system records would support that discussion.

**Build.**

1. Classify fields by sensitivity and define a sample retention policy for the fictional shop. Map where customer identifiers, derived features, backups, and outbound exports exist.
2. Simulate a deletion request for one synthetic customer. Trace effects across raw storage, warehouse, and an export. Document what can be removed immediately, what follows a retention schedule, and how a restore can reapply deletions.
3. Keep an audit record with an opaque request ID and aggregate counts. Verify that a replay of old source data follows the chosen deletion policy.

**Save.** Put the inventory, retention matrix, and deletion runbook under `project/governance/privacy/`.

**Check.** The affected customer is unavailable through the relevant serving interfaces. Your evidence explains the status of raw files, exports, backups, and replay.

## Reading

- Delivery and infrastructure. [GitHub Actions](https://docs.github.com/actions) · [Argo CD](https://argo-cd.readthedocs.io/) · [Terraform](https://developer.hashicorp.com/terraform/docs) · [OpenTofu](https://opentofu.org/docs/)
- Operations and governance. [Prometheus](https://prometheus.io/docs/) · [OpenLineage](https://openlineage.io/docs/)
- Regulatory case studies. [European Commission on GDPR](https://commission.europa.eu/law/law-topic/data-protection/legal-framework-eu-data-protection_en) · [GovInfo on ECPA](https://www.govinfo.gov/app/details/STATUTE-100/STATUTE-100-Pg1848) · [European Commission on the AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)
