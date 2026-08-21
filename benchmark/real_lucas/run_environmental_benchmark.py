from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .ancillary import ancillary_audit, find_ancillary_file, merge_ancillary, prepare_ancillary, read_ancillary
from .config import (
    B0_CONTEXT_FEATURES,
    B0_DOCS_DIR,
    B0_R2_REFERENCE,
    B1_DOCS_DIR,
    B1_ENVIRONMENTAL_FEATURES,
    DATA_DIR,
    DOCS_DIR,
    ROOT,
    SELECTED_COUNTRIES,
)
from .evaluate import run_benchmark, write_json
from .features import agricultural_subset, normalise_lucas, trails_country_subset
from .io import LucasDataMissing, find_primary_lucas_table


def _table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    return df.to_markdown(index=False)


def _load_b0() -> dict:
    path = B0_DOCS_DIR / "results.json"
    if not path.exists():
        path = DOCS_DIR / "results.json"
    if not path.exists():
        return {"spatial_holdout": {"random_forest": {"r2": B0_R2_REFERENCE}}}
    return json.loads(path.read_text(encoding="utf-8"))


def _relative(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _feature_manifest(primary: pd.DataFrame) -> list[str]:
    requested = [*B0_CONTEXT_FEATURES, *B1_ENVIRONMENTAL_FEATURES]
    return [feature for feature in requested if feature in primary.columns and primary[feature].nunique(dropna=True) > 1]


def _deltas(b0: dict, b1: dict) -> dict:
    b0_rf = b0["spatial_holdout"]["random_forest"]
    b1_rf = b1["spatial_holdout"]["random_forest"]
    return {
        "b0_random_forest": b0_rf,
        "b1_random_forest": b1_rf,
        "delta_r2": round(float(b1_rf["r2"] - b0_rf["r2"]), 4),
        "delta_mae": round(float(b1_rf["mae"] - b0_rf["mae"]), 4),
        "delta_rmse": round(float(b1_rf["rmse"] - b0_rf["rmse"]), 4),
        "mae_reduction_percent": round(float((b0_rf["mae"] - b1_rf["mae"]) / b0_rf["mae"] * 100), 2),
        "rmse_reduction_percent": round(float((b0_rf["rmse"] - b1_rf["rmse"]) / b0_rf["rmse"] * 100), 2),
    }


def _write_b1_reports(raw_ancillary, prepared_ancillary, merged, audit, b0, b1, deltas) -> None:
    B1_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    importance = pd.DataFrame(b1["feature_importance"])
    comparison = pd.DataFrame([
        {"benchmark": "B0 context-only", **deltas["b0_random_forest"]},
        {"benchmark": "B1 environmental", **deltas["b1_random_forest"]},
    ])
    loco = pd.DataFrame(b1["leave_one_country_out"]).T.reset_index().rename(columns={"index": "held_out"})
    b1_spatial = pd.DataFrame(b1["spatial_holdout"]).T.reset_index().rename(columns={"index": "model"})
    ancillary_missing = (
        merged[B1_ENVIRONMENTAL_FEATURES]
        .isna()
        .mean()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"index": "feature", 0: "missing_fraction"})
    )
    merge_coverage = int(merged[B1_ENVIRONMENTAL_FEATURES].notna().any(axis=1).sum())

    (B1_DOCS_DIR / "README.md").write_text(
        f"""# B1 Environmental LUCAS Benchmark

B1 extends the frozen B0 context-only benchmark with official LUCAS 2015 ancillary environmental covariates joined by `Point_ID`/`POI`. It uses the same agricultural subset, spatial hold-out, calibration split, leave-one-country-out protocol and random seeds as B0.

Raw LUCAS files remain excluded from git.

## Increment Over Frozen B0

- B0 Random Forest R2: {deltas['b0_random_forest']['r2']}
- B1 Random Forest R2: {deltas['b1_random_forest']['r2']}
- Delta R2: {deltas['delta_r2']}
- MAE change: {deltas['delta_mae']} g kg-1 ({deltas['mae_reduction_percent']}% reduction)
- RMSE change: {deltas['delta_rmse']} g kg-1 ({deltas['rmse_reduction_percent']}% reduction)
- B1 conformal empirical coverage: {b1['spatial_holdout']['conformal']['empirical_coverage']}

Interpretation: B1 improves MAE slightly, but B0 remains stronger on R2 and RMSE for the fixed spatial hold-out. The ancillary features therefore add useful average-error signal without improving all benchmark criteria.

## Outputs

- `results.json`: machine-readable B1 results and B0 comparison.
- `results.md`: spatial hold-out and country transfer tables.
- `feature_importance.md`: Random Forest importance aggregated to original predictors.
- `ancillary_audit.md`: join coverage and accepted/rejected ancillary variables.
- `../BENCHMARK_COMPARISON.md`: compact B0/B1 comparison.
""",
        encoding="utf-8",
    )
    (B1_DOCS_DIR / "results.md").write_text(
        f"""# B1 Environmental Benchmark Results

The B1 benchmark is compared against frozen B0 context-only results without changing the validation protocol or choosing features based on test-set performance.

## B0 vs B1 Random Forest

{_table(comparison)}

## Spatial / Group Hold-Out

{_table(b1_spatial)}

## Leave-One-Country-Out Transfer

{_table(loco)}

## Conformal Prediction

Nominal coverage: {b1['spatial_holdout']['conformal']['nominal_coverage']}  
Empirical coverage: {b1['spatial_holdout']['conformal']['empirical_coverage']}  
Mean interval width: {b1['spatial_holdout']['conformal']['mean_interval_width']} g kg-1  
Median interval width: {b1['spatial_holdout']['conformal']['median_interval_width']} g kg-1
""",
        encoding="utf-8",
    )
    (B1_DOCS_DIR / "feature_importance.md").write_text(
        f"""# B1 Feature Importance

Random Forest impurity importance is computed on the B1 spatial-training model and aggregated from transformed one-hot features back to original predictors. It is diagnostic only and was not used to select B1 features.

{_table(importance.head(40))}
""",
        encoding="utf-8",
    )
    (B1_DOCS_DIR / "ancillary_audit.md").write_text(
        f"""# B1 Ancillary Data Audit

Official join key: topsoil `Point_ID` to ancillary `POI`.  
Ancillary raw records: {len(raw_ancillary)}  
Prepared ancillary records: {len(prepared_ancillary)}  
B1 primary agricultural records: {len(merged)}  
Primary records with any ancillary value: {merge_coverage}

## Accepted Feature Manifest

{', '.join(b1['features_used'])}

## Missingness

{_table(ancillary_missing)}

## Ancillary Feature Decisions

{_table(audit)}
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "BENCHMARK_COMPARISON.md").write_text(
        f"""# LUCAS Benchmark Comparison

Frozen B0 is the context-only benchmark. B1 adds official LUCAS 2015 ancillary environmental/contextual variables using the official `Point_ID`/`POI` join and keeps the same spatial hold-out and leave-one-country-out protocol.

| Benchmark | RF MAE | RF RMSE | RF R2 | Conformal coverage |
|---|---:|---:|---:|---:|
| B0 context-only | {deltas['b0_random_forest']['mae']} | {deltas['b0_random_forest']['rmse']} | {deltas['b0_random_forest']['r2']} | {b0['spatial_holdout']['conformal']['empirical_coverage']} |
| B1 environmental | {deltas['b1_random_forest']['mae']} | {deltas['b1_random_forest']['rmse']} | {deltas['b1_random_forest']['r2']} | {b1['spatial_holdout']['conformal']['empirical_coverage']} |

Incremental change: R2 {deltas['delta_r2']}, MAE {deltas['delta_mae']} g kg-1, RMSE {deltas['delta_rmse']} g kg-1. B1 improves MAE modestly, while B0 remains better on R2 and RMSE under the identical spatial hold-out.

B1 features were pre-specified from deployment-available environmental/contextual variables and were not selected by test-set performance.
""",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run B1 SoilTwin-MRV LUCAS environmental benchmark.")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()

    try:
        raw_path, raw = find_primary_lucas_table(args.data_dir)
        ancillary_path = find_ancillary_file(args.data_dir)
    except LucasDataMissing as exc:
        print(exc)
        return 2

    df, columns = normalise_lucas(raw)
    selected = trails_country_subset(df)
    agri, agri_rule = agricultural_subset(selected)
    primary = agri if len(agri) >= 50 else selected

    raw_ancillary = read_ancillary(ancillary_path)
    prepared_ancillary = prepare_ancillary(raw_ancillary)
    merged = merge_ancillary(primary, prepared_ancillary)
    audit = ancillary_audit(raw_ancillary, prepared_ancillary, merged)
    features = _feature_manifest(merged)

    b1, _ = run_benchmark(merged, features_override=features, figure_prefix="b1-environmental")
    b0 = _load_b0()
    deltas = _deltas(b0, b1)
    b1.update({
        "benchmark_id": "B1_environmental",
        "baseline": "B0_context_only",
        "raw_topsoil_file_used": _relative(raw_path),
        "raw_ancillary_file_used": _relative(ancillary_path),
        "join_key": {"topsoil": "Point_ID", "ancillary": "POI"},
        "selected_countries": SELECTED_COUNTRIES,
        "raw_records": int(len(raw)),
        "selected_country_records": int(len(selected)),
        "primary_subset": "agricultural" if primary is agri else "all selected-country records",
        "primary_subset_records": int(len(primary)),
        "agricultural_subset_rule": agri_rule,
        "columns_detected": columns,
        "country_counts": selected["_country"].value_counts().sort_index().to_dict(),
        "agricultural_country_counts": agri["_country"].value_counts().sort_index().to_dict(),
        "ancillary_records": int(len(raw_ancillary)),
        "ancillary_joined_records": int(merged[B1_ENVIRONMENTAL_FEATURES].notna().any(axis=1).sum()),
        "b0_comparison": deltas,
        "feature_selection_note": "B1 variables were pre-specified from official deployment-available environmental/contextual covariates, not selected by test-set performance.",
    })
    write_json(B1_DOCS_DIR / "results.json", b1)
    _write_b1_reports(raw_ancillary, prepared_ancillary, merged, audit, b0, b1, deltas)
    print(f"B1 environmental benchmark complete. Results written to {B1_DOCS_DIR}")
    print(pd.Series(deltas).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
