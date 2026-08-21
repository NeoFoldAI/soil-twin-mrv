# Real LUCAS Benchmark Results

The LUCAS benchmark is an independent retrospective public-data evaluation and is not presented as TRAILS4SOIL Living Lab field validation.

## Spatial / Group Hold-Out

| model             |    n |      mae |     rmse |       r2 |   median_absolute_error |   soc_min |   soc_max |   nominal_coverage |   empirical_coverage |   mean_interval_width |   median_interval_width |   calibration_samples |
|:------------------|-----:|---------:|---------:|---------:|------------------------:|----------:|----------:|-------------------:|---------------------:|----------------------:|------------------------:|----------------------:|
| global_median     | 1694 |  11.4669 |  31.3179 |  -0.0461 |                  5.7    |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| country_median    | 1694 |  10.89   |  30.7342 |  -0.0075 |                  5.2    |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| random_forest     | 1694 |  10.365  |  24.6572 |   0.3515 |                  5.5483 |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| gradient_boosting | 1694 |  10.4264 |  26.6764 |   0.241  |                  5.8502 |       0.2 |     534.8 |             nan    |             nan      |              nan      |                nan      |                   nan |
| conformal         |  nan | nan      | nan      | nan      |                nan      |     nan   |     nan   |               0.95 |               0.9681 |               70.5774 |                 70.5774 |                   853 |

## Leave-One-Country-Out Transfer

| held_out      | country   |    n |     mae |    rmse |      r2 |   median_absolute_error |   soc_min |   soc_max |
|:--------------|:----------|-----:|--------:|--------:|--------:|------------------------:|----------:|----------:|
| ES            | Spain     | 2413 |  9.003  | 16.969  |  0.1628 |                  5.4302 |       0.1 |     406.1 |
| PT            | Portugal  |  203 |  8.8315 | 12.7053 |  0.1917 |                  6.7996 |       3.2 |      75.4 |
| AT            | Austria   |  285 | 16.4721 | 29.6732 |  0.1583 |                 10.2644 |       4   |     291.3 |
| DE            | Germany   | 1226 | 15.5544 | 42.9276 |  0.1004 |                  8.6989 |       4.7 |     534.8 |
| RO            | Romania   |  811 | 11.3261 | 17.9142 | -0.3341 |                  8.9092 |       1.4 |     354.7 |
| SI            | Slovenia  |   42 | 16.0121 | 22.6223 | -0.1978 |                  9.9073 |       8.5 |      92.5 |
| macro_average | nan       |  nan | 12.8665 | 23.8019 |  0.0136 |                  8.3349 |     nan   |     nan   |

## Conformal Prediction

Nominal coverage: 0.95  
Empirical coverage: 0.9681  
Mean interval width: 70.5774 g kg-1  
Median interval width: 70.5774 g kg-1
