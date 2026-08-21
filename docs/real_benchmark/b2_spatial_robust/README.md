# B2 Spatially Robust Environmental Benchmark

B2 keeps the B0/B1 outer spatial hold-out frozen and performs model, feature-family and target-transformation selection using only the B0/B1 training portion. The conformal calibration and outer spatial test partitions are not used for selection.

Selected configuration:

- Feature family: F4_environmental_core
- Model: random_forest
- Target: raw
- Inner spatial-CV RMSE / MAE / R2: 25.412 / 10.8326 / 0.2438
- Frozen outer RMSE / MAE / R2: 25.5872 / 9.9293 / 0.3017
- Conformal empirical coverage: 0.9581

B2 success is defined as a valid nested spatial benchmark, not as reaching a predetermined R2.

Interpretation: B2 improves MAE and conformal interval width relative to B0/B1, but it does not beat B0 on the predeclared primary RMSE criterion or on R2. B0 therefore remains the primary predictive benchmark for proposal claims.
