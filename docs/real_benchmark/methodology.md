# Methodology

Status: **pipeline implemented; benchmark pending authorised local LUCAS 2015 TOPSOIL data**.

The benchmark targets LUCAS measured organic carbon (`OC`, g kg-1) for Spain, Portugal, Austria, Germany, Romania and Slovenia. The primary experiment uses deployable/contextual covariates only: coordinates, country/region, land-cover/use descriptors and ancillary environmental variables when available in the authorised LUCAS table.

Validation strategy:

1. Spatial/group hold-out using geographic grid blocks.
2. Separate train/calibration/test partitions for split conformal prediction.
3. Leave-one-country-out transfer tests for ES, PT, AT, DE, RO and SI.
4. Baselines: global median, country median, Random Forest and Gradient Boosting.

No SoilGrids SOC predictor or same-sample laboratory shortcuts are used in the primary benchmark.
