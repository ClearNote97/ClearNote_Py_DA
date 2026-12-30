"""Entrada del pipeline:  uv run python -m scripts.run_pipeline --corte 2026-03-31"""

import argparse
from datetime import date

from src.pipelines.main_pipeline import CORTE, main

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Corre el pipeline hasta una fecha de corte")
    parser.add_argument("--corte", type=date.fromisoformat, default=CORTE, help="AAAA-MM-DD")
    main(corte=parser.parse_args().corte)
