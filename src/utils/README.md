# src/utils — Cross-cutting utilities (pandas)

- `clean_whitespace.py` — normalizes whitespace, empty → null, drops empty rows.
- `format_variables.py` — dates, integers and decimals. It asks for the format (`date_format`, `timestamp_unit`, `decimal`)
  and **fails if something does not convert**; with `errors="null"` it leaves it empty and says how many there were.
- `index_management.py` — consolidates unique identifiers across several DataFrames.
- `provenance.py` — leaves an `.origin.json` next to each deliverable: input (with its hash, if it is a file), cutoff date,
  run and code version. If that version ends in `-dirty`, there were changes not yet committed to git.
- `experiments.py` — saves every run of a model in MLflow, with its origin, seed and parameters, also if it fails. Group
  `mlflow`. To see them: `uv run mlflow ui --backend-store-uri sqlite:///output/experiments/mlflow.db`.

```python
data = {"source": path, "cutoff": cutoff, "seed": 7, "params": {"depth": 4}}
with experiment("risk", **data) as mlflow:
    model = train(...)
    mlflow.log_metric("missed_cases", 12)
    mlflow.sklearn.log_model(model, name="model")
```

The model is saved without examples containing real personal data ([CB-025](../../docs/standard/rules/CB-025.md)).

**It does not monitor a model in use** ([CB-036](../../docs/standard/rules/CB-036.md)): it saves the metrics, but comparing
and alerting are programmed separately. If there are many columns, there is Evidently, a library that compares new data
with the training data.

None of them modifies the DataFrame it receives.
