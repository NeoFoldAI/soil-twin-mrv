# B1 Environmental LUCAS Benchmark

B1 extends the frozen B0 context-only benchmark with official LUCAS 2015 ancillary environmental covariates joined by `Point_ID`/`POI`. It uses the same agricultural subset, spatial hold-out, calibration split, leave-one-country-out protocol and random seeds as B0.

Raw LUCAS files remain excluded from git.

## Increment Over Frozen B0

- B0 Random Forest R2: 0.3515
- B1 Random Forest R2: 0.3133
- Delta R2: -0.0382
- MAE change: -0.1309 g kg-1 (1.26% reduction)
- RMSE change: 0.7165 g kg-1 (-2.91% reduction)
- B1 conformal empirical coverage: 0.9575

Interpretation: B1 improves MAE slightly, but B0 remains stronger on R2 and RMSE for the fixed spatial hold-out. The ancillary features therefore add useful average-error signal without improving all benchmark criteria.

## Outputs

- `results.json`: machine-readable B1 results and B0 comparison.
- `results.md`: spatial hold-out and country transfer tables.
- `feature_importance.md`: Random Forest importance aggregated to original predictors.
- `ancillary_audit.md`: join coverage and accepted/rejected ancillary variables.
- `../BENCHMARK_COMPARISON.md`: compact B0/B1 comparison.
