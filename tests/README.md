# `tests/` — formal verification (the gate)

**pytest** tests that show something works **before** you accept it.

- **It is committed.** It is the door between rough exploration (`sandbox/`) and the deliverable (`output/`).
- Every fixed bug gets a test that **reproduces it before the fix**; cover the happy path + edge cases + empty case.
- They run with no network or database: `uv run pytest`. The exception is `test_sql_real.py`, which is skipped unless
  you ask for it (`RUN_SQL_TESTS=mssql`) and uses the credentials in `.env`.
- `test_experiments.py` needs the `mlflow` group; if it is off, the test is skipped.
- `test_structure.py` watches the size of files and classes. If you adopt the template in a project with long files,
  list them in `LEGACY`: from then on they can only shrink.
- `test_contract.py` watches `README_AGENTS.md` and `docs/contract/`: links, size, and that the rules that always apply
  stay in plain sight.
- `test_standard.py` watches `docs/standard/`: no broken links, loose rules or long files.
