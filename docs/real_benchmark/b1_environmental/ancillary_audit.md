# B1 Ancillary Data Audit

Official join key: topsoil `Point_ID` to ancillary `POI`.  
Ancillary raw records: 21859  
Prepared ancillary records: 21859  
B1 primary agricultural records: 4980  
Primary records with any ancillary value: 4980

## Accepted Feature Manifest

LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use, CLIMA_Cod, Elevation_ancillary, Slope, Aspect_sin, Aspect_cos, BioGeo, Soil_Group, Soil_Code, AlpsConv, Natura2000_present, BIO1, BIO2, BIO3, BIO4, BIO5, BIO6, BIO7, BIO8, BIO9, BIO10, BIO11, BIO12, BIO13, BIO14, BIO15, BIO16, BIO17, BIO18, BIO19

## Missingness

| feature             |   missing_fraction |
|:--------------------|-------------------:|
| Aspect_sin          |         0.00100402 |
| Aspect_cos          |         0.00100402 |
| CLIMA_Cod           |         0          |
| BIO7                |         0          |
| BIO18               |         0          |
| BIO17               |         0          |
| BIO16               |         0          |
| BIO15               |         0          |
| BIO14               |         0          |
| BIO13               |         0          |
| BIO12               |         0          |
| BIO11               |         0          |
| BIO10               |         0          |
| BIO9                |         0          |
| BIO8                |         0          |
| BIO5                |         0          |
| BIO6                |         0          |
| Elevation_ancillary |         0          |
| BIO4                |         0          |
| BIO3                |         0          |
| BIO2                |         0          |
| BIO1                |         0          |
| Natura2000_present  |         0          |
| AlpsConv            |         0          |
| Soil_Code           |         0          |
| Soil_Group          |         0          |
| BioGeo              |         0          |
| Slope               |         0          |
| BIO19               |         0          |

## Ancillary Feature Decisions

| feature              | status                          | reason                                                                                                |
|:---------------------|:--------------------------------|:------------------------------------------------------------------------------------------------------|
| POI                  | rejected                        | Official join key only; not a predictor.                                                              |
| CLIMA_Cod            | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| Elevation            | accepted-as-Elevation_ancillary | Deployment-available topographic covariate.                                                           |
| Slope                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| Aspect               | accepted-as-sin-cos             | Deployment-available terrain orientation encoded cyclically.                                          |
| BioGeo               | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| Natura2000_sitecode1 | rejected                        | High-cardinality protected-site code; converted only to binary availability context.                  |
| Natura2000_sitecode2 | rejected                        | High-cardinality protected-site code; converted only to binary availability context.                  |
| Soil_Group           | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| Soil_Code            | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO1                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO2                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO3                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO4                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO5                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO6                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO7                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO8                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO9                 | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO10                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO11                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO12                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO13                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO14                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO15                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO16                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO17                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO18                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| BIO19                | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| AlpsConv             | accepted                        | Official ancillary environmental/contextual covariate available before SOC sampling.                  |
| Natura2000_present   | accepted-derived                | Binary protected-area-code availability flag derived without using high-cardinality site identifiers. |
| _merge_coverage      | diagnostic                      | 4980 of 4980 primary records have at least one ancillary value.                                       |
