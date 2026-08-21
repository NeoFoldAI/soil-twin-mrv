# LUCAS Benchmark Comparison

Frozen B0 is the context-only benchmark. B1 adds official LUCAS 2015 ancillary environmental/contextual variables using the official `Point_ID`/`POI` join and keeps the same spatial hold-out and leave-one-country-out protocol.

| Benchmark | RF MAE | RF RMSE | RF R2 | Conformal coverage |
|---|---:|---:|---:|---:|
| B0 context-only | 10.365 | 24.6572 | 0.3515 | 0.9681 |
| B1 environmental | 10.2341 | 25.3737 | 0.3133 | 0.9575 |

Incremental change: R2 -0.0382, MAE -0.1309 g kg-1, RMSE 0.7165 g kg-1. B1 improves MAE modestly, while B0 remains better on R2 and RMSE under the identical spatial hold-out.

B1 features were pre-specified from deployment-available environmental/contextual variables and were not selected by test-set performance.
