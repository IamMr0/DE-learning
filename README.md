# Data Engineering Learning Repo

Build a retail data platform while working through the [data engineering learning plan](docs/learning-plan.md). The plan starts with Python, SQL, and a small batch pipeline, then adds warehouses, distributed processing, streaming, cloud infrastructure, data governance, and serving.

Start the [intensive ten-week plan](docs/learning-plan.md). Budget 18–24 hours per week for one full-stack project pair, the [assigned roadmap topics](docs/roadmap-by-week.md) and a [production exercise](docs/production-exercises.md). The course uses all 32 labs and asks you to complete ten independent builds.

## Run Week 1

From the repository root, use Python 3.12 or later and Node.js 24. The first command publishes the result of a real loopback HTTP transfer. The remaining commands start the shared Next.js app.

```sh
python -m project.weeks --lab 1
cd studio
npm ci
npm run dev
```

Open `http://127.0.0.1:3000/weeks/1`. You should see **3 CSV rows**, **200** for the source request, **404** for the missing file, and **Connection refused** after shutdown. Then build the library drop-box project in the same [Week 1 brief](docs/projects/week-01.md#independent-project--library-drop-box-handoff) and check the branch totals against its fixture.

Use the [weekly worker guide](docs/weekly-workers.md) for coaching, the [retail course](project/README.md) for the integrated pipeline, and the [Studio runbook](studio/README.md) for a production build.

The ten projects progress from ingestion and SQL through batch ETL, dbt, orchestration, Spark, streaming, governance, and BI. Week 10 ends with a reproducible release and a recovery drill. [Weekly projects and acceptance checks](docs/learning-plan.md#the-ten-project-pairs)

Use the [roadmap coverage index](docs/roadmap-coverage.md) to find where a topic or tool is studied. [Local roadmap PDF](docs/data-engineer.pdf) · [Interactive roadmap](https://roadmap.sh/data-engineer)
