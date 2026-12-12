# Study week 5 · Supporting lab 20 · Infrastructure as code and drift

Use the worked example for the [Week 5 production exercise](../production-exercises.md#week-5). The independent build below is additional practice.

[Course lesson](../course/19-operations.md#week-20-infrastructure-as-code)

## Worked project

Run from the repository root.

```text
python -m project.weeks --week 20 --output .lab/studio
```

Read the [Python lab](../../project/weeks/w20.py). The IaC simulation writes separately managed dev and prod files and state. Dev first plans create and converges to a no-op after apply. An external edit changes the observed digest and triggers replace. Repair restores convergence. Dev teardown removes its local file and state while the prod plan remains a no-op.

Run the lesson's Terraform or OpenTofu plan and apply exercise in a disposable environment. Check exit code 0 for a clean plan and 2 for drift with `-detailed-exitcode`. Tear down only the disposable resource and verify its file is gone.

### Deployment check

Set `STUDIO_DATA_DIR` to the absolute path of the published `.lab/studio` directory and start the web process. Request `GET /api/weeks/20` and open `/weeks/20`. Verify that the API returns `week: 20` and that the page shows the same probes and values. [Shared studio startup](README.md#run-the-reference-product)

## Independent project · Museum exhibit inventory infrastructure

A museum needs a private store for approved exhibit inventories and a way to inspect configuration drift. Use a small fixture manifest per environment with `environment,dataset,reader_prefix,retention_days`. Set the dataset to `exhibits`, use `approved/` as the reader prefix, and set retention to 7 days in dev and 30 in prod.

Create a reusable Terraform or OpenTofu module that manages a local manifest and isolated state for each environment. Add an AWS, Azure or Google Cloud design for the equivalent storage and scoped reader. Build a run step that persists plan evidence, environment and detected changes in SQLite or a JSON audit log. Expose `GET /api/inventory-infra?env=dev` and render planned, observed and reconciled state for operators.

### Acceptance and operations

- Format and validate the configuration, apply dev, and record a no-op plan with exit code 0. Introduce drift by editing the generated dev manifest outside Terraform, capture exit code 2, then repair and confirm the plan is clear.
- Tear down dev and confirm the prod resource and state remain intact. The API and page should reflect dev teardown while retaining prod status.
- Show separate state locations and enforce read-only API access to published audit evidence. Document how shared state locks would protect concurrent applies, where credentials live, and how to scope an identity to `approved/`.

Plan about nine hours. Spend one hour on fixtures and design, three on the pipeline and persistence, two on serving and UI, two on failure and deployment checks, and one on the runbook. Reuse the studio shell, table components and SQLite helpers where they fit.
