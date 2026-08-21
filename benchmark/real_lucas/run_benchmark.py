from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .config import DATA_DIR, DOCS_DIR, ROOT, SELECTED_COUNTRIES
from .evaluate import run_benchmark, write_json
from .features import agricultural_subset, leakage_table, normalise_lucas, trails_country_subset
from .io import LucasDataMissing, find_primary_lucas_table
from .reporting import write_missing_reports, write_reports


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SoilTwin-MRV retrospective LUCAS 2015 benchmark.")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--subset", choices=["agricultural", "all"], default="agricultural")
    args = parser.parse_args()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        raw_path, raw = find_primary_lucas_table(args.data_dir)
    except LucasDataMissing as exc:
        write_missing_reports(args.data_dir, str(exc))
        print(exc)
        return 2

    df, columns = normalise_lucas(raw)
    selected = trails_country_subset(df)
    agri, agri_rule = agricultural_subset(selected)
    primary = agri if args.subset == "agricultural" and len(agri) >= 50 else selected
    subset_note = "agricultural" if primary is agri else "all selected-country records"
    leakage = leakage_table(raw)
    results, features = run_benchmark(primary)
    try:
        raw_file_used = str(raw_path.relative_to(ROOT))
    except ValueError:
        raw_file_used = str(raw_path)
    results.update({
        "raw_file_used": raw_file_used,
        "selected_countries": SELECTED_COUNTRIES,
        "raw_records": int(len(raw)),
        "selected_country_records": int(len(selected)),
        "primary_subset": subset_note,
        "primary_subset_records": int(len(primary)),
        "agricultural_subset_rule": agri_rule,
        "columns_detected": columns,
        "country_counts": selected["_country"].value_counts().sort_index().to_dict(),
        "agricultural_country_counts": agri["_country"].value_counts().sort_index().to_dict(),
    })
    write_json(DOCS_DIR / "results.json", results)
    write_reports(raw, selected, agri, primary, leakage, results)
    print(f"Benchmark complete. Results written to {DOCS_DIR}")
    print(pd.Series(results["spatial_holdout"]["random_forest"]).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
