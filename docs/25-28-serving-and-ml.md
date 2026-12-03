# Weeks 25 to 28 Serving and Machine Learning

[Worked lessons and code](course/25-serving.md) · [Learning plan](learning-plan.md) · [Weeks 19 to 24](19-24-reliability-and-governance.md) · [Capstone](capstone.md)

Serve the shop's metrics to analysts, send selected records back to an operational system, and prepare versioned datasets for a small model.

## Week 25 Analytics and business intelligence

**Learn.** Study metric definitions, dimensions, filters, analytical datasets, semantic layers, and dashboard refresh. Compare Power BI, Tableau, Looker, and Streamlit by how they define metrics, query data, and serve users. Learn the difference between report freshness and source freshness.

**Build.**

1. Use Streamlit with the warehouse mart or choose another BI tool. Show daily gross sales, distinct completed orders, currency, latest successful data date, and filters by product category or date. Use a read-only role for database access.
2. Document how completed orders behave across categories when one order spans several categories. Compare the dashboard results with an independent SQL query for one date and one filter combination.

**Save.** Put the dashboard, metric dictionary, and sample screenshots or exported results in `project/serving/`.

**Check.** Both metric checks agree with SQL. A user who sees a stale result can tell which data date is displayed and where to report a problem.

## Week 26 Reverse ETL

**Learn.** Trace ETL into analytics stores and reverse ETL from analytics to operational destinations. Compare activation use cases, identity mapping, sync cadence, field allowlists, consent flags, retries, and deletion or suppression. Review the roles of Census, Hightouch, and Segment. Distinguish warehouse-to-destination sync from event collection and routing.

**Build.**

1. Write a customer-segment export from the warehouse to a local destination table or mock CRM. Choose an external ID, specify an allowlist of exported fields, and track a run checkpoint and destination response.
2. Simulate a partial destination failure, a duplicate retry, and a customer who becomes ineligible. Reconcile the source segment and destination state after recovery.

**Save.** Put the export job, fixtures, field mapping, and reconciliation query in `project/activation/`.

**Check.** Retries converge to the same destination records, ineligible records are suppressed or removed according to the contract, and restricted fields are absent.

## Week 27 Machine learning data preparation

**Learn.** Study supervised and unsupervised learning, features, labels, simple baselines, train/validation/test datasets, temporal splits, class imbalance, metrics, and data leakage. Focus on how an engineer delivers and reproduces the dataset. Learn point-in-time correctness for training and scoring features.

**Build.**

1. Define a synthetic prediction problem, such as whether a customer places an order in the seven days after a reference date. Build features available as of the reference date and labels from the subsequent window. Exclude examples whose label window extends beyond the available data.
2. Split by time, keeping complete label windows within the intended boundaries or using a documented gap. Train a small scikit-learn baseline with a fixed seed and one appropriate evaluation metric. Test a deliberate future-data leakage case.

**Save.** Put feature SQL, dataset build steps, split manifest, and baseline results in `project/ml/`.

**Check.** Every feature has a source timestamp at or before the example reference time. The future-data test fails as expected, and the same data version and seed reproduce the split.

## Week 28 MLOps handoff

**Learn.** Study experiment tracking, data and model versioning, reproducible training, model registries, batch versus online inference, feature stores, drift, and rollback. Review training-serving skew and how data contracts and monitoring can catch it.

**Build.**

1. Track the baseline using local MLflow or a versioned run manifest with dataset identity, code revision, metrics, parameters, and model artifact. Build a batch scoring job that loads a selected version.
2. Check serving feature names and types against training. Simulate a schema change or a shift in the score distribution. Record how you would pause scoring and return to a previous valid model and dataset.

**Save.** Put the scoring job, run records, feature schema, and rollback note under `project/ml/`.

**Check.** One scoring run can be reconstructed from its model, code, and dataset identifiers. Malformed features fail before scoring, and a rollback produces the earlier fixture scores.

## Reading

- BI and analytics. [Streamlit](https://docs.streamlit.io/) · [Power BI](https://learn.microsoft.com/power-bi/) · [Data Analyst roadmap](https://roadmap.sh/data-analyst) · [BI Analyst roadmap](https://roadmap.sh/bi-analyst)
- Activation. [Hightouch documentation](https://hightouch.com/docs) · [Segment documentation](https://segment.com/docs/)
- ML. [scikit-learn guide](https://scikit-learn.org/stable/user_guide.html) · [MLflow](https://mlflow.org/docs/latest/) · [AI and Data Scientist roadmap](https://roadmap.sh/ai-data-scientist) · [Machine Learning roadmap](https://roadmap.sh/machine-learning) · [MLOps roadmap](https://roadmap.sh/mlops)
