# B2 Limitations

- B2 is still a retrospective LUCAS benchmark, not TRAILS4SOIL field validation.
- Model and feature-family selection used inner spatial CV, but the final result remains one fixed outer split.
- High-SOC observations were retained; errors at high SOC are reported diagnostically rather than filtered.
- Soil_Group and Soil_Code are treated as deployment-available official ancillary context, not same-sample laboratory measurements.
- No XGBoost/CatBoost run is reported because those packages were not already installed.
- The optional global + regional calibration experiment is not reported because a leakage-free country recalibration design would require additional within-country training/calibration splits and would no longer be directly comparable to the frozen B0/B1 LOCO protocol.
