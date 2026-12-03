# Data Engineering Learning Repo

Build a retail data platform while working through the [data engineering learning plan](docs/learning-plan.md). The plan starts with Python, SQL, and a small batch pipeline, then adds warehouses, distributed processing, streaming, cloud infrastructure, data governance, and serving.

Start with the [runnable course](project/README.md) or go straight to the [Week 1 worked lesson](docs/course/01-foundations.md#week-1-the-role-and-development-tools). The 32-week schedule assumes 8–10 hours per week. Each week combines concepts, code, an exercise, and results you can check.

```text
python -m project --work .lab/retail demo
python -m unittest discover -s project/tests -v
```

| Weeks | Focus |
| --- | --- |
| [1–6](docs/course/01-foundations.md) | Development tools, Python, SQL, databases, ingestion, and batch ETL |
| [7–12](docs/course/07-storage.md) | Dimensional modeling, dbt, file formats, warehouses, NoSQL, and cloud |
| [13–18](docs/course/13-processing.md) | Airflow, Hadoop, Spark, messaging, stream processing, and Kubernetes |
| [19–24](docs/course/19-operations.md) | Testing, CI/CD, infrastructure as code, monitoring, security, and governance |
| [25–28](docs/course/25-serving.md) | BI, reverse ETL, machine learning data, and MLOps |
| [29–32](docs/course/29-capstone.md) | Integrate the platform, test recovery, and publish a reproducible project |

Use the [roadmap coverage index](docs/roadmap-coverage.md) to find where a topic or tool is studied. [Local roadmap PDF](docs/data-engineer.pdf) · [Interactive roadmap](https://roadmap.sh/data-engineer)
