# LUCAS Benchmark Comparison

B0 is the frozen context-only benchmark. B1 adds the full official ancillary environmental set. B2 performs nested spatial model/feature-family/target selection using only the frozen training partition, then evaluates once on the unchanged outer spatial test set.

| benchmark         |    n |     mae |    rmse |     r2 |   median_absolute_error |   soc_min |   soc_max |   coverage |
|:------------------|-----:|--------:|--------:|-------:|------------------------:|----------:|----------:|-----------:|
| B0 context-only   | 1694 | 10.365  | 24.6572 | 0.3515 |                  5.5483 |       0.2 |     534.8 |     0.9681 |
| B1 environmental  | 1694 | 10.2341 | 25.3737 | 0.3133 |                  5.6739 |       0.2 |     534.8 |     0.9575 |
| B2 spatial robust | 1694 |  9.9293 | 25.5872 | 0.3017 |                  5.5796 |       0.2 |     534.8 |     0.9581 |

B2 selected `F4_environmental_core` with `random_forest` and `raw` target. It improves MAE, but does not outperform B0 on the predeclared RMSE-primary criterion or on R2; B0 therefore remains the primary predictive benchmark for TRAILS4SOIL proposal claims.
