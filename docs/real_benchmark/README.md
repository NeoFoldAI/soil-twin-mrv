# Real-World LUCAS Benchmark

This folder contains reproducibility instructions, audit reports, leakage audit, benchmark results and proposal-ready figures for the retrospective LUCAS 2015 TOPSOIL benchmark.

Official source: European Commission JRC / ESDAC LUCAS 2015 TOPSOIL, DOI `10.2905/JRC.FKE6470`.

Raw LUCAS files are licensed/registration-controlled and are intentionally excluded from the public repository. The benchmark expects an authorised local copy under:

```text
data/external/lucas2015/
```

Re-run the benchmark with:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_benchmark
```

## Current Computed Run

- Raw records: 21859
- Selected-country records: 7936
- Primary subset: agricultural (4980 records)
- Spatial hold-out test records: 1694
- Random Forest MAE/RMSE/R2: 10.365 / 24.6572 / 0.3515
- Split conformal empirical coverage: 0.9681 at 95% nominal coverage

## Files

- `lucas_dataset_audit.md`: dataset, filtering and country-count audit.
- `leakage_audit.md`: accepted/rejected/diagnostic-only predictor decisions.
- `methodology.md`: modelling and validation protocol.
- `results.md`: benchmark metrics.
- `limitations.md`: interpretation limits and disclaimers.
- `PROPOSAL_TEXT.md`: proposal-ready paragraph with required disclaimer.
- `figures/real-lucas-observed-vs-predicted.png`
- `figures/real-lucas-country-transfer.png`
- `figures/real-lucas-conformal-calibration.png`
