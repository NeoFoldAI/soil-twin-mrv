# Leakage Audit

Primary benchmark rejects SOC-derived fields, point/sample identifiers and same-sample laboratory chemistry/texture variables. Diagnostic-only variables are listed but not used in primary models.

## Candidate Feature Decisions

| feature   | status          | reason                                                                       |
|:----------|:----------------|:-----------------------------------------------------------------------------|
| Point_ID  | rejected        | Identifier, target, SOC-derived, or same-sample laboratory shortcut.         |
| Coarse    | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| Clay      | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| Sand      | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| Silt      | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| pH_CaCl2  | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| pH_H20    | rejected        | Identifier, target, SOC-derived, or same-sample laboratory shortcut.         |
| EC        | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| OC        | rejected        | Identifier, target, SOC-derived, or same-sample laboratory shortcut.         |
| CaCO3     | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| P         | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| N         | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| K         | diagnostic-only | Same-sample laboratory/soil property; useful only for secondary diagnostics. |
| LC        | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| LU        | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| NUTS_0    | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| NUTS_1    | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| NUTS_2    | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| NUTS_3    | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| LC0_Desc  | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| LC1_Desc  | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| LU1_Desc  | accepted        | Contextual geography/land-cover covariate available to an MRV system.        |
| _lon      | rejected        | Internal derived target/helper column.                                       |
| _lat      | rejected        | Internal derived target/helper column.                                       |

## Predictors Used

LC, LU, NUTS_0, NUTS_1, NUTS_2, NUTS_3, LC0_Desc, LC1_Desc, LU1_Desc, _lat, _lon, _country, _land_cover, _land_use
