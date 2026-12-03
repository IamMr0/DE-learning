# Weeks 25 to 28 Serving and Machine Learning

[Course home](../../project/README.md) · [Weeks 19 to 24](19-operations.md) · [Weeks 29 to 32](29-capstone.md)

## Week 25 Analytics and business intelligence

A BI model exposes dimensions for slicing and measures for calculations. A semantic layer keeps definitions consistent across reports. Import mode refreshes a dataset on a schedule. Direct query reads the source when a report requests data and can add load. Both modes need timestamp and freshness definitions that consumers can see.

```text
python -m project --work .lab/serving demo
python -m project --work .lab/serving sales
python -m project --work .lab/serving report
```

Open `.lab/serving/sales.html` from your file browser. Expect USD 30.00 with one completed order on January 1 and USD 32.50 with two completed orders on January 2. The report displays the latest sales date in view. The [serving query](../../project/serving.py) opens SQLite in read-only mode. The production-style permissions exercise lives in week 22.

```text
python -m pip install streamlit
python -m streamlit run project/integrations/dashboard.py --server.address 127.0.0.1 -- --work .lab/serving
```

Filter to Electronics. Expect 2,500 cents on January 1 and 1,250 on January 2. O1 contains both categories. Counting it once in each category demonstrates why you recompute distinct order counts at the selected grain. Study Power BI's semantic models and DAX, Tableau's visual analytics, Looker's modeling with LookML, and Streamlit's Python application model. See [the serving comparisons](tools.md#serving-activation-and-ml) for a metric example.

**Practice.** Compare the dashboard with an independent query for a day and category. Add a date range filter, state the currency and timezone, and display a separate timestamp for the last successful processing run. Compare both timestamps after rerunning historical data.

## Week 26 Reverse ETL and destination reconciliation

ETL brings source data into an analytical platform. Reverse ETL takes derived records back to an operational destination. Common uses include lead prioritization, audiences, and lifecycle messaging. Match identities through stable external IDs. Agree on fields, cadence, consent or eligibility, retry rules, and removal of records that leave a segment.

```text
python -m project --work .lab/serving activate
python -m project --work .lab/serving activate --fail
python -m project --work .lab/serving activate
python -m project --work .lab/serving suppress C1 --request-id serving-demo
python -m project --work .lab/serving activate
```

The first sync writes exactly two rows containing an external ID and a segment. The second command fails before the mock destination commits. The retry converges back to the same two rows. The last sync excludes C1. A real remote API may commit before returning a timeout. Use a stable upsert key, store acknowledgments for reconciliation, and make removal explicit on a retry. Compare Hightouch and Census for warehouse-driven activation and Segment for event routing, identity, and destination workflows.

**Practice.** Inspect the destination and list which source fields never leave the warehouse. Simulate a timeout after a destination write and design how a later retry can verify success without inserting a duplicate. Explain when an incremental sync needs a tombstone or an eligibility check.

## Week 27 Features labels and point-in-time data

Supervised learning predicts a known label. Unsupervised methods find structure without labels. A feature is a model input. A label is the outcome for an example. A baseline gives you a comparison before tuning a model. Temporal splits approximate predicting future observations from historical data. Prevent feature leakage and prevent the training label horizon from reaching into later evaluation periods.

```text
python -m project --work .lab/ml train
python -m unittest discover -s project/tests -k ml -v
```

The [training lab](../../project/ml.py) creates a reproducible set of synthetic purchases for 16 customers. Each example uses the previous week through its reference day as a feature and the following week for its label. Gaps between splits keep label windows on their side of each boundary. Expect 144 train, 80 validation, and 128 test examples. The baseline fits one logistic curve, measures accuracy and Brier score, and compares with a constant-probability baseline. Accuracy measures decisions at the chosen threshold. Brier score measures squared probability error and also captures calibration.

For operational data, an event time before a prediction is insufficient when the value was only available to consumers later. A point-in-time feature needs rules for both event time and data availability. The leakage test rejects an explicit request to use future activity.

**Practice.** Compare metrics against the constant baseline. Write a SQL feature query that joins activity on the customer key and bounds each event by the reference time. Add a deliberately leaking feature, show the test catches it, and explain why random splitting could hide the problem. [scikit-learn user guide](https://scikit-learn.org/stable/user_guide.html)

## Week 28 Model tracking scoring and drift

Tracking records the data, code, parameters, and results of a training run. A registry links approved model versions with serving decisions. Batch inference scores a dataset periodically. Online inference serves requests under a latency budget. Feature stores can make feature definitions and versions reusable. Training-serving skew occurs when inference features are computed or delivered differently from training features.

In PowerShell, capture the returned model ID. The model JSON and training JSON Lines files are named by their SHA-256 digests.

```powershell
$run = python -m project --work .lab/ml train | ConvertFrom-Json
python -m project --work .lab/ml score $run.model_id 2
python -m project --work .lab/ml drift $run.model_id 6 7 7
python -m project --work .lab/ml score $run.model_id 8
```

In Bash, run `train`, copy the 64-character `model_id`, and pass it as the first argument after `score` or `drift`. Expect a probability between zero and one for input 2, a flagged mean shift for inputs 6, 7, and 7, and a rejected feature value of 8. The small fixture threshold demonstrates one drift signal. Use larger windows, label delay, and baseline behavior when choosing an operational alert. Use the prior valid model ID to reproduce a deployment and compare scores.

```text
python -m pip install mlflow
python -m project.integrations.mlflow_lab --work .lab/mlflow
```

The [MLflow example](../../project/integrations/mlflow_lab.py) logs dataset and model IDs, training code digest, metrics, and the artifact. The core scorer uses an explicit model ID with checksum verification. Both paths run locally. [MLflow tracking documentation](https://mlflow.org/docs/latest/ml/tracking/)

**Practice.** Trace a score back to its feature calculation, versioned training dataset, and model. Save a previous model ID before you change the training code. Score the same fixture against both versions and write a rollback decision based on schema and quality, with a follow-up drift check.
