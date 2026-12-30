"""Pipeline entry point:  uv run python -m scripts.run_pipeline --cutoff 2026-03-31"""

import argparse
from datetime import date

from src.pipelines.main_pipeline import CUTOFF, main

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Runs the pipeline up to a cutoff date")
    parser.add_argument("--cutoff", type=date.fromisoformat, default=CUTOFF, help="YYYY-MM-DD")
    main(cutoff=parser.parse_args().cutoff)
