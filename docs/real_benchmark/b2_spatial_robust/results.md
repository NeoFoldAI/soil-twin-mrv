# B2 Spatially Robust Results

## B0 / B1 / B2 Comparison

| benchmark         |    n |     mae |    rmse |     r2 |   median_absolute_error |   soc_min |   soc_max |   coverage |
|:------------------|-----:|--------:|--------:|-------:|------------------------:|----------:|----------:|-----------:|
| B0 context-only   | 1694 | 10.365  | 24.6572 | 0.3515 |                  5.5483 |       0.2 |     534.8 |     0.9681 |
| B1 environmental  | 1694 | 10.2341 | 25.3737 | 0.3133 |                  5.6739 |       0.2 |     534.8 |     0.9575 |
| B2 spatial robust | 1694 |  9.9293 | 25.5872 | 0.3017 |                  5.5796 |       0.2 |     534.8 |     0.9581 |

## Frozen Outer Spatial Test

|    n |    mae |    rmse |     r2 |   median_absolute_error |   soc_min |   soc_max |
|-----:|-------:|--------:|-------:|------------------------:|----------:|----------:|
| 1694 | 9.9293 | 25.5872 | 0.3017 |                  5.5796 |       0.2 |     534.8 |

## Conformal Prediction

Nominal coverage: 0.95  
Empirical coverage: 0.9581  
Mean interval width: 56.7824 g kg-1  
Median interval width: 56.7824 g kg-1

## Leave-One-Country-Out Transfer

| held_out      | country   |    n |     mae |    rmse |      r2 |   median_absolute_error |   soc_min |   soc_max |
|:--------------|:----------|-----:|--------:|--------:|--------:|------------------------:|----------:|----------:|
| ES            | Spain     | 2413 | 10.4586 | 16.4061 |  0.2175 |                  8.6375 |       0.1 |     406.1 |
| PT            | Portugal  |  203 |  9.9974 | 12.407  |  0.2292 |                  8.3284 |       3.2 |      75.4 |
| AT            | Austria   |  285 | 14.8928 | 29.3171 |  0.1784 |                  8.6627 |       4   |     291.3 |
| DE            | Germany   | 1226 | 17.0691 | 43.2797 |  0.0856 |                 11.3205 |       4.7 |     534.8 |
| RO            | Romania   |  811 | 11.2426 | 17.4419 | -0.2647 |                  9.1184 |       1.4 |     354.7 |
| SI            | Slovenia  |   42 | 11.1986 | 15.9852 |  0.4019 |                  6.8855 |       8.5 |      92.5 |
| macro_average | nan       |  nan | 12.4765 | 22.4728 |  0.1413 |                  8.8255 |     nan   |     nan   |

## B0 / B1 / B2 Country Transfer Comparison

| country_code   | country   | benchmark         |    n |     mae |    rmse |      r2 |   median_absolute_error |   soc_min |   soc_max |
|:---------------|:----------|:------------------|-----:|--------:|--------:|--------:|------------------------:|----------:|----------:|
| ES             | Spain     | B0 context-only   | 2413 |  9.003  | 16.969  |  0.1628 |                  5.4302 |       0.1 |     406.1 |
| ES             | Spain     | B1 environmental  | 2413 | 11.156  | 17.0416 |  0.1557 |                  9.1822 |       0.1 |     406.1 |
| ES             | Spain     | B2 spatial robust | 2413 | 10.4586 | 16.4061 |  0.2175 |                  8.6375 |       0.1 |     406.1 |
| PT             | Portugal  | B0 context-only   |  203 |  8.8315 | 12.7053 |  0.1917 |                  6.7996 |       3.2 |      75.4 |
| PT             | Portugal  | B1 environmental  |  203 |  9.0029 | 12.2116 |  0.2533 |                  6.6159 |       3.2 |      75.4 |
| PT             | Portugal  | B2 spatial robust |  203 |  9.9974 | 12.407  |  0.2292 |                  8.3284 |       3.2 |      75.4 |
| AT             | Austria   | B0 context-only   |  285 | 16.4721 | 29.6732 |  0.1583 |                 10.2644 |       4   |     291.3 |
| AT             | Austria   | B1 environmental  |  285 | 17.1632 | 30.5258 |  0.1092 |                  9.6331 |       4   |     291.3 |
| AT             | Austria   | B2 spatial robust |  285 | 14.8928 | 29.3171 |  0.1784 |                  8.6627 |       4   |     291.3 |
| DE             | Germany   | B0 context-only   | 1226 | 15.5544 | 42.9276 |  0.1004 |                  8.6989 |       4.7 |     534.8 |
| DE             | Germany   | B1 environmental  | 1226 | 23.9999 | 45.3828 | -0.0054 |                 17.9021 |       4.7 |     534.8 |
| DE             | Germany   | B2 spatial robust | 1226 | 17.0691 | 43.2797 |  0.0856 |                 11.3205 |       4.7 |     534.8 |
| RO             | Romania   | B0 context-only   |  811 | 11.3261 | 17.9142 | -0.3341 |                  8.9092 |       1.4 |     354.7 |
| RO             | Romania   | B1 environmental  |  811 | 16.8152 | 22.2092 | -1.0505 |                 16.0441 |       1.4 |     354.7 |
| RO             | Romania   | B2 spatial robust |  811 | 11.2426 | 17.4419 | -0.2647 |                  9.1184 |       1.4 |     354.7 |
| SI             | Slovenia  | B0 context-only   |   42 | 16.0121 | 22.6223 | -0.1978 |                  9.9073 |       8.5 |      92.5 |
| SI             | Slovenia  | B1 environmental  |   42 | 14.3273 | 19.1617 |  0.1406 |                 10.4627 |       8.5 |      92.5 |
| SI             | Slovenia  | B2 spatial robust |   42 | 11.1986 | 15.9852 |  0.4019 |                  6.8855 |       8.5 |      92.5 |
