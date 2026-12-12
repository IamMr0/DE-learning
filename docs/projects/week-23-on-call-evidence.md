# Study Week 8 on-call drill evidence

Ran `python -m project.observability.oncall_drill` on 2026-12-11 with Windows, Python 3.15.3, Docker 29.10.1, Docker Compose 5.8.1, Prometheus 3.5.0 and an isolated PostgreSQL 16 container. The artifacts below were captured in `.lab/oncall/run-v66joe2o/`.

| UTC observation | Evidence | Publication age | `RetailBatchStale` | Failed runs |
| --- | --- | ---: | --- | ---: |
| 12:29:17 | `01-good.json` | 9 s | Inactive | 0 |
| 12:29:18 | `02-stale.json` and `failed-publish.log` | 601 s | Breach confirmed by local health | 1 |
| 12:29:42 | `03-pending.json` | 615 s | Pending | 1 |
| 12:30:42 | `04-firing.json` | 675 s | Firing | 1 |
| 12:30:57 | `05-recovered.json` | 4 s | Inactive | 1 |

The CLI exited with status 1 before commit. Its structured error matched failed audit run `c5bb30eb0b884584872f8abb08bfd914` for `2025-01-02`. The old success `b1e2ffd8e6f54651b6b088567412470a` and the 3,150-cent publication were preserved. In all Prometheus samples the target was up and `RetailExporterUnavailable` was inactive.

The targeted rerun `f3e3c7901ba948328ccc4c3bff873fa8` reconciled January 2 to 3,250 cents and two completed orders. January 1 reconciled to 3,000 cents and one completed order, with identical facts and audit history. Its sole run ID `64a2f145abbe4c42907b9c010ff1f51b` also appears in both the good and recovered checkpoints.

- `postgres-access.log` records the reporting role reading the two daily aggregates and the `raw access correctly denied` notice. The SQL check also passed for absence of a write grant on the view.
- `week-24.json` records two CRM rows in the old backup and one after applying the external suppression ledger and syncing. Replaying sales also left one eligible row.
- `stack-cleanup.log` records removal of the three containers, network, and local metrics image. Docker returned no matching containers, volumes, or local image after cleanup.

[Run the drill](week-23.md#required-on-call-production-drill)
