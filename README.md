# Data Engineering Learning Repo

Build a retail data platform while working through the [data engineering learning plan](docs/learning-plan.md). The plan starts with Python, SQL, and a small batch pipeline, then adds warehouses, distributed processing, streaming, cloud infrastructure, data governance, and serving.

Start with [Week 1](docs/projects/week-01.md). Allow 8–10 hours per week. Each week pairs a worked data product with a different product you design, implement, and operate. The [project index](docs/projects/README.md#choose-a-project-pair) lists all 32 pairs.

## Run Week 1

From the repository root, use Python 3.12 or later and Node.js 24. The first command publishes the result of a real loopback HTTP transfer. The remaining commands start the shared Next.js app.

```sh
python -m project.weeks --week 1
cd studio
npm ci
npm run dev
```

Open `http://127.0.0.1:3000/weeks/1`. You should see **3 CSV rows**, **200** for the source request, **404** for the missing file, and **Connection refused** after shutdown. Then build the library drop-box project in the same [Week 1 brief](docs/projects/week-01.md#independent-project--library-drop-box-handoff) and check the branch totals against its fixture.

Use the [weekly worker guide](docs/weekly-workers.md) for coaching, the [retail course](project/README.md) for the integrated pipeline, and the [Studio runbook](studio/README.md) for a production build.

| Weeks | Focus |
| --- | --- |
| [1–6](docs/course/01-foundations.md) | Development tools, Python, SQL, databases, ingestion, and batch ETL |
| [7–12](docs/course/07-storage.md) | Dimensional modeling, dbt, file formats, warehouses, NoSQL, and cloud |
| [13–18](docs/course/13-processing.md) | Airflow, Hadoop, Spark, messaging, stream processing, and Kubernetes |
| [19–24](docs/course/19-operations.md) | Testing, CI/CD, infrastructure as code, monitoring, security, and governance |
| [25–28](docs/course/25-serving.md) | BI, reverse ETL, machine learning data, and MLOps |
| [29–32](docs/course/29-capstone.md) | Integrate the platform, test recovery, and publish a reproducible project |

Use the [roadmap coverage index](docs/roadmap-coverage.md) to find where a topic or tool is studied. [Local roadmap PDF](docs/data-engineer.pdf) · [Interactive roadmap](https://roadmap.sh/data-engineer)
