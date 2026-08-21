# B1 Environmental Benchmark Results

The B1 benchmark is compared against frozen B0 context-only results without changing the validation protocol or choosing features based on test-set performance.

## B0 vs B1 Random Forest

| benchmark        |    n |     mae |    rmse |     r2 |   median_absolute_error |   soc_min |   soc_max |
|:-----------------|-----:|--------:|--------:|-------:|------------------------:|----------:|----------:|
| B0 context-only  | 1694 | 10.365  | 24.6572 | 0.3515 |                  5.5483 |       0.2 |     534.8 |
| B1 environmental | 1694 | 10.2341 | 25.3737 | 0.3133 |                  5.6739 |       0.2 |     534.8 |

## Spatial / Group Hold-Out

| model             |    n |      mae |     rmse |       r2 |   median_absolute_error |   soc_min |   soc_max |   nominal_coverage |   empirical_coverage |   mean_interval_width |   median_interval_width |   calibration_samples |
|:------------------|-----:|---------:|---------:|---------:|------------------------:|----------:|----------:|-------------------:|---------------------:|----------------------:|------------------------:|----------------------:|
| global_median     | 1694 |  11.4669 |  31.3179 |  -0.0461 |                  5.7    |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| country_median    | 1694 |  10.89   |  30.7342 |  -0.0075 |                  5.2    |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| random_forest     | 1694 |  10.2341 |  25.3737 |   0.3133 |                  5.6739 |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| gradient_boosting | 1694 |  10.8295 |  27.3893 |   0.1999 |                  5.6353 |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| conformal         |  nan | nan      | nan      | nan      |                nan      |     nan   |     nan   |               0.95 |               0.9575 |               62.3331 |                 62.3331 |                   853 |

## Leave-One-Country-Out Transfer

| held_out      | country   |    n |     mae |    rmse |      r2 |   median_absolute_error |   soc_min |   soc_max |
|:--------------|:----------|-----:|--------:|--------:|--------:|------------------------:|----------:|----------:|
| ES            | Spain     | 2413 | 11.156  | 17.0416 |  0.1557 |                  9.1822 |       0.1 |     406.1 |
| PT            | Portugal  |  203 |  9.0029 | 12.2116 |  0.2533 |                  6.6159 |       3.2 |      75.4 |
| AT            | Austria   |  285 | 17.1632 | 30.5258 |  0.1092 |                  9.6331 |       4   |     291.3 |
| DE            | Germany   | 1226 | 23.9999 | 45.3828 | -0.0054 |                 17.9021 |       4.7 |     534.8 |
| RO            | Romania   |  811 | 16.8152 | 22.2092 | -1.0505 |                 16.0441 |       1.4 |     354.7 |
| SI            | Slovenia  |   42 | 14.3273 | 19.1617 |  0.1406 |                 10.4627 |       8.5 |      92.5 |
| macro_average | nan       |  nan | 15.4108 | 24.4221 | -0.0662 |                 11.64   |     nan   |     nan   |

## Conformal Prediction

Nominal coverage: 0.95  
Empirical coverage: 0.9575  
Mean interval width: 62.3331 g kg-1  
Median interval width: 62.3331 g kg-1
