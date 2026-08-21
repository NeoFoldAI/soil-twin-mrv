# Real LUCAS Benchmark Methodology

The benchmark uses authorised local LUCAS 2015 TOPSOIL records and targets laboratory-measured organic carbon (OC, g kg-1). The primary experiment uses deployable/contextual covariates only: coordinates, country/region, land-cover/use descriptors and ancillary environmental variables if present in the authorised table. Same-sample chemistry, texture and identifiers are excluded.

Validation uses spatial block train/calibration/test partitioning plus leave-one-country-out transfer tests across Spain, Portugal, Austria, Germany, Romania and Slovenia. Split conformal prediction is calibrated on a held-out calibration set and evaluated on the spatial test set.
