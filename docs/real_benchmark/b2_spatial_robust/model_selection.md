# B2 Model Selection

The outer spatial test and conformal calibration sets were held out during selection. XGBoost and CatBoost were not used because they were not already installed, and adding a large dependency solely for this benchmark was avoided.

## Feature Families

| feature_family             |   n_features | features                                                                                                                                                                                                                                                                                                                                                                   |
|:---------------------------|-------------:|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| F0_context_baseline        |           14 | LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use                                                                                                                                                                                                                                                         |
| F1_topography              |           18 | LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use, Elevation_ancillary, Slope, Aspect_sin, Aspect_cos                                                                                                                                                                                                     |
| F2_climate_core            |           22 | LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use, BIO1, BIO4, BIO5, BIO6, BIO12, BIO15, BIO16, BIO17                                                                                                                                                                                                     |
| F3_topography_climate_core |           26 | LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use, Elevation_ancillary, Slope, Aspect_sin, Aspect_cos, BIO1, BIO4, BIO5, BIO6, BIO12, BIO15, BIO16, BIO17                                                                                                                                                 |
| F4_environmental_core      |           29 | LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use, Elevation_ancillary, Slope, Aspect_sin, Aspect_cos, BIO1, BIO4, BIO5, BIO6, BIO12, BIO15, BIO16, BIO17, Soil_Group, Soil_Code, BioGeo                                                                                                                  |
| F5_full_b1                 |           43 | LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use, CLIMA_Cod, Elevation_ancillary, Slope, Aspect_sin, Aspect_cos, BioGeo, Soil_Group, Soil_Code, AlpsConv, Natura2000_present, BIO1, BIO2, BIO3, BIO4, BIO5, BIO6, BIO7, BIO8, BIO9, BIO10, BIO11, BIO12, BIO13, BIO14, BIO15, BIO16, BIO17, BIO18, BIO19 |

## Climate Core Definitions

| feature   | definition                           |
|:----------|:-------------------------------------|
| BIO1      | Annual mean temperature              |
| BIO4      | Temperature seasonality              |
| BIO5      | Maximum temperature of warmest month |
| BIO6      | Minimum temperature of coldest month |
| BIO12     | Annual precipitation                 |
| BIO15     | Precipitation seasonality            |
| BIO16     | Precipitation of wettest quarter     |
| BIO17     | Precipitation of driest quarter      |

## Selected Candidate

```json
{
  "feature_family": "F4_environmental_core",
  "model_family": "random_forest",
  "target": "raw",
  "params": {
    "n_estimators": 180,
    "max_depth": null,
    "min_samples_leaf": 3,
    "max_features": "sqrt"
  },
  "features": [
    "LC",
    "LU",
    "NUTS_0",
    "NUTS_1",
    "NUTS_2",
    "NUTS_3",
    "LC0_Desc",
    "LC1_Desc",
    "LU1_Desc",
    "_lat",
    "_lon",
    "_country",
    "_land_cover",
    "_land_use",
    "Elevation_ancillary",
    "Slope",
    "Aspect_sin",
    "Aspect_cos",
    "BIO1",
    "BIO4",
    "BIO5",
    "BIO6",
    "BIO12",
    "BIO15",
    "BIO16",
    "BIO17",
    "Soil_Group",
    "Soil_Code",
    "BioGeo"
  ],
  "mean_mae": 10.8326,
  "mean_rmse": 25.412,
  "mean_r2": 0.2438,
  "mean_median_absolute_error": 6.3103,
  "selection_rule": "Minimum inner spatial-CV RMSE, tie-broken by MAE then R2."
}
```
