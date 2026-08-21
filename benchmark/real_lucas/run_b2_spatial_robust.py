from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .ancillary import find_ancillary_file, merge_ancillary, prepare_ancillary, read_ancillary
from .b2_spatial_robust import (
    BIOCLIM_DEFINITIONS,
    B2_DOCS_DIR,
    CLIMATE_CORE,
    comparison_rows,
    create_comparison_figure,
    candidate_grid,
    evaluate_final,
    evaluate_loco,
    feature_families,
    load_frozen_results,
    redundancy_audit,
    score_candidate,
    select_candidate,
    stratified_diagnostics,
)
from .config import DATA_DIR, SELECTED_COUNTRIES
from .evaluate import split_train_cal_test, write_json
from .features import add_spatial_blocks, agricultural_subset, normalise_lucas, trails_country_subset
from .io import LucasDataMissing, find_primary_lucas_table


def _table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    return df.to_markdown(index=False)


def _write_reports(
    df,
    train,
    families,
    corr,
    strong_pairs,
    cv_results,
    selected,
    outer_metrics,
    predictions,
    importance,
    loco,
    diagnostics,
    comparison,
    b0,
    b1,
    b2,
) -> None:
    B2_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    cv_df = pd.DataFrame(cv_results).sort_values(["mean_rmse", "mean_mae", "mean_r2"], ascending=[True, True, False])
    compact_cv = cv_df.drop(columns=["fold_metrics", "features"])
    comparison_df = pd.DataFrame(comparison)
    family_rows = pd.DataFrame([
        {"feature_family": name, "n_features": len(features), "features": ", ".join(features)}
        for name, features in families.items()
    ])
    climate_rows = pd.DataFrame([{"feature": f, "definition": BIOCLIM_DEFINITIONS[f]} for f in CLIMATE_CORE])
    loco_df = pd.DataFrame(loco).T.reset_index().rename(columns={"index": "held_out"})
    country_compare_rows = []
    for code, name in SELECTED_COUNTRIES.items():
        for label, source in [
            ("B0 context-only", b0["leave_one_country_out"]),
            ("B1 environmental", b1["leave_one_country_out"]),
            ("B2 spatial robust", loco),
        ]:
            if code in source and "mae" in source[code]:
                country_compare_rows.append({"country_code": code, "country": name, "benchmark": label, **source[code]})
    country_compare = pd.DataFrame(country_compare_rows)

    (B2_DOCS_DIR / "README.md").write_text(
        f"""# B2 Spatially Robust Environmental Benchmark

B2 keeps the B0/B1 outer spatial hold-out frozen and performs model, feature-family and target-transformation selection using only the B0/B1 training portion. The conformal calibration and outer spatial test partitions are not used for selection.

Selected configuration:

- Feature family: {selected['feature_family']}
- Model: {selected['model_family']}
- Target: {selected['target']}
- Inner spatial-CV RMSE / MAE / R2: {selected['mean_rmse']} / {selected['mean_mae']} / {selected['mean_r2']}
- Frozen outer RMSE / MAE / R2: {outer_metrics['rmse']} / {outer_metrics['mae']} / {outer_metrics['r2']}
- Conformal empirical coverage: {outer_metrics['conformal']['empirical_coverage']}

B2 success is defined as a valid nested spatial benchmark, not as reaching a predetermined R2.

Interpretation: B2 improves MAE and conformal interval width relative to B0/B1, but it does not beat B0 on the predeclared primary RMSE criterion or on R2. B0 therefore remains the primary predictive benchmark for proposal claims.
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "inner_cv_results.md").write_text(
        f"""# Inner Spatial-CV Results

Inner grouped CV was run only on the frozen training partition using `_spatial_block` groups. Rows are ranked by the predeclared selection rule: RMSE first, then MAE, then R2.

{_table(compact_cv)}
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "model_selection.md").write_text(
        f"""# B2 Model Selection

The outer spatial test and conformal calibration sets were held out during selection. XGBoost and CatBoost were not used because they were not already installed, and adding a large dependency solely for this benchmark was avoided.

## Feature Families

{_table(family_rows)}

## Climate Core Definitions

{_table(climate_rows)}

## Selected Candidate

```json
{json.dumps({k: v for k, v in selected.items() if k != 'fold_metrics'}, indent=2)}
```
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "redundancy_audit.md").write_text(
        f"""# Redundancy Audit

Numeric predictor redundancy was audited on the frozen training partition only. Correlations are predictor-predictor correlations; no SOC correlation was used for feature selection.

## Strong Correlations, |r| >= 0.85

{_table(strong_pairs)}

## Numeric Correlation Matrix

{_table(corr.reset_index().rename(columns={"index": "feature"}))}
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "results.md").write_text(
        f"""# B2 Spatially Robust Results

## B0 / B1 / B2 Comparison

{_table(comparison_df)}

## Frozen Outer Spatial Test

{_table(pd.DataFrame([{k: v for k, v in outer_metrics.items() if k not in ['conformal', 'outer_split']}]))}

## Conformal Prediction

Nominal coverage: {outer_metrics['conformal']['nominal_coverage']}  
Empirical coverage: {outer_metrics['conformal']['empirical_coverage']}  
Mean interval width: {outer_metrics['conformal']['mean_interval_width']} g kg-1  
Median interval width: {outer_metrics['conformal']['median_interval_width']} g kg-1

## Leave-One-Country-Out Transfer

{_table(loco_df)}

## B0 / B1 / B2 Country Transfer Comparison

{_table(country_compare)}
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "feature_importance.md").write_text(
        f"""# B2 Feature Importance

Importance is reported only for model families exposing impurity-based importances and is diagnostic only. It was not used to choose the B2 configuration.

{_table(importance.head(40))}
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "limitations.md").write_text(
        """# B2 Limitations

- B2 is still a retrospective LUCAS benchmark, not TRAILS4SOIL field validation.
- Model and feature-family selection used inner spatial CV, but the final result remains one fixed outer split.
- High-SOC observations were retained; errors at high SOC are reported diagnostically rather than filtered.
- Soil_Group and Soil_Code are treated as deployment-available official ancillary context, not same-sample laboratory measurements.
- No XGBoost/CatBoost run is reported because those packages were not already installed.
- The optional global + regional calibration experiment is not reported because a leakage-free country recalibration design would require additional within-country training/calibration splits and would no longer be directly comparable to the frozen B0/B1 LOCO protocol.
""",
        encoding="utf-8",
    )
    (B2_DOCS_DIR / "diagnostics.md").write_text(
        f"""# B2 Stratified Diagnostics

SOC thresholds are derived from the frozen training partition only.

## SOC Range Thresholds

{_table(pd.DataFrame(diagnostics['soc_range_thresholds']))}

## SOC Ranges

{_table(pd.DataFrame(diagnostics['soc_range']))}

## Country

{_table(pd.DataFrame(diagnostics['country']))}

## Broad Land Cover

{_table(pd.DataFrame(diagnostics['land_cover']))}

## Soil Group

{_table(pd.DataFrame(diagnostics['soil_group']))}
""",
        encoding="utf-8",
    )


def _update_comparison(comparison, b2) -> None:
    df = pd.DataFrame(comparison)
    path = B2_DOCS_DIR.parent / "BENCHMARK_COMPARISON.md"
    path.write_text(
        f"""# LUCAS Benchmark Comparison

B0 is the frozen context-only benchmark. B1 adds the full official ancillary environmental set. B2 performs nested spatial model/feature-family/target selection using only the frozen training partition, then evaluates once on the unchanged outer spatial test set.

{_table(df)}

B2 selected `{b2['selected']['feature_family']}` with `{b2['selected']['model_family']}` and `{b2['selected']['target']}` target. It improves MAE, but does not outperform B0 on the predeclared RMSE-primary criterion or on R2; B0 therefore remains the primary predictive benchmark for TRAILS4SOIL proposal claims.
""",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run B2 nested spatially robust LUCAS benchmark.")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()

    try:
        _, raw = find_primary_lucas_table(args.data_dir)
        ancillary_path = find_ancillary_file(args.data_dir)
    except LucasDataMissing as exc:
        print(exc)
        return 2

    df, _ = normalise_lucas(raw)
    selected_countries = trails_country_subset(df)
    agri, _ = agricultural_subset(selected_countries)
    primary = agri if len(agri) >= 50 else selected_countries
    ancillary = prepare_ancillary(read_ancillary(ancillary_path))
    merged = merge_ancillary(primary, ancillary)
    modelling = add_spatial_blocks(merged).dropna(subset=["_soc", "_lat", "_lon"]).copy()

    train_idx, cal_idx, test_idx = split_train_cal_test(modelling)
    train = modelling.iloc[train_idx].copy()
    families = feature_families(modelling)
    corr, strong_pairs = redundancy_audit(train)

    cv_results = []
    for idx, candidate in enumerate(candidate_grid(families), start=1):
        features = families[candidate.feature_family]
        cv_results.append(score_candidate(candidate, train, features))
        if idx % 24 == 0:
            print(f"Completed {idx} B2 inner-CV candidates")

    selected = select_candidate(cv_results)
    outer_metrics, predictions, importance = evaluate_final(modelling, selected)
    loco = evaluate_loco(modelling, selected)
    diagnostics = stratified_diagnostics(predictions, train)
    b0, b1 = load_frozen_results()
    b2 = {
        "benchmark_id": "B2_spatial_robust",
        "selected": selected,
        "outer_test": outer_metrics,
        "leave_one_country_out": loco,
        "stratified_diagnostics": diagnostics,
        "feature_importance": importance.to_dict(orient="records"),
        "feature_families": families,
        "selected_countries": SELECTED_COUNTRIES,
        "outer_split_indices_note": "Uses benchmark.real_lucas.evaluate.split_train_cal_test with unchanged seeds and spatial blocks.",
        "selection_note": "Feature family, model family, hyperparameters and raw/log target were selected using the frozen training partition only.",
    }
    comparison = comparison_rows(b0, b1, b2)
    b2["comparison"] = comparison
    write_json(B2_DOCS_DIR / "results.json", b2)
    _write_reports(modelling, train, families, corr, strong_pairs, cv_results, selected, outer_metrics, predictions, importance, loco, diagnostics, comparison, b0, b1, b2)
    _update_comparison(comparison, b2)
    create_comparison_figure(comparison)
    print(f"B2 spatial robust benchmark complete. Results written to {B2_DOCS_DIR}")
    print(pd.Series({"selected_feature_family": selected["feature_family"], "selected_model": selected["model_family"], "selected_target": selected["target"], **outer_metrics}).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
