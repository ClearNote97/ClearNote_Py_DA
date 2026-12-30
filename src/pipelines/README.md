# src/pipelines — Data flows

Extract (file or `run_query()`) → transform (`utils/`) → validate → apply the cutoff date → save to `output/`, with its
origin next to it.
`main_pipeline.py` is a **working example** with synthetic data: replace it with yours.
What is stable lives here; rough exploration goes in `sandbox/`.

Before you write a load, read [data flows](../../docs/standard/topics/data-flows.md): repeating without duplicating, what to
do with bad or late rows, and how to record the origin.
