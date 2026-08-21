from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import DOCS_DIR, FIGURE_DIR, SELECTED_COUNTRIES


def _table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_No rows._"
    return df.to_markdown(index=False)


def write_missing_reports(data_dir: Path, message: str) -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / "README.md").write_text(
        f"""# Real-World LUCAS Benchmark

Status: **not yet computed** because the licensed raw LUCAS 2015 TOPSOIL dataset is not present locally.

Expected local folder:

```text
{data_dir}
```

The raw dataset requires registration/licensing and must not be committed or redistributed. Place an authorised copy of the LUCAS 2015 TOPSOIL table under the expected folder, then run:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_benchmark
```

Official source: European Commission JRC / ESDAC LUCAS 2015 TOPSOIL, DOI `10.2905/JRC.FKE6470`.

Message from loader:

```text
{message}
```
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "lucas_dataset_audit.md").write_text(
        """# LUCAS Dataset Audit

Status: **pending authorised local LUCAS 2015 TOPSOIL data**.

No benchmark metrics are reported because no raw LUCAS file was available locally. Once an authorised file is placed in `data/external/lucas2015/`, this report will include total records, six-country subset counts, SOC unit/distribution, missingness, agricultural land-cover distribution, country sample counts, outlier notes and available ancillary variables.

Filtering rules will be reported explicitly; records are not silently removed.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "leakage_audit.md").write_text(
        """# Leakage Audit

Status: **pending authorised local LUCAS 2015 TOPSOIL data**.

The implemented audit rejects SOC-derived fields, same-sample laboratory chemistry/texture variables, post-target information and unique identifiers. Laboratory nitrogen, phosphorus, potassium, pH, CaCO3, electrical conductivity, particle-size fractions and point/sample IDs are not used in the primary benchmark.

When data is present, this file will list every candidate feature as `accepted`, `rejected` or `diagnostic-only` with a reason.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "methodology.md").write_text(
        """# Methodology

Status: **pipeline implemented; benchmark pending authorised local LUCAS 2015 TOPSOIL data**.

The benchmark targets LUCAS measured organic carbon (`OC`, g kg-1) for Spain, Portugal, Austria, Germany, Romania and Slovenia. The primary experiment uses deployable/contextual covariates only: coordinates, country/region, land-cover/use descriptors and ancillary environmental variables when available in the authorised LUCAS table.

Validation strategy:

1. Spatial/group hold-out using geographic grid blocks.
2. Separate train/calibration/test partitions for split conformal prediction.
3. Leave-one-country-out transfer tests for ES, PT, AT, DE, RO and SI.
4. Baselines: global median, country median, Random Forest and Gradient Boosting.

No SoilGrids SOC predictor or same-sample laboratory shortcuts are used in the primary benchmark.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "results.md").write_text(
        """# Results

Status: **not computed**.

The authorised LUCAS 2015 TOPSOIL raw table is not present locally. Therefore no sample counts, metrics, conformal coverage or proposal figures are reported. This prevents accidental fabrication of real-data benchmark results.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "limitations.md").write_text(
        """# Limitations

- Raw LUCAS data requires registration/licensing and is intentionally excluded from the public repository.
- Until an authorised local copy is provided, no real-data metrics can be computed.
- The future benchmark will be retrospective and independent, not TRAILS4SOIL Living Lab field validation.
- Agricultural subset mapping depends on official land-cover/use descriptions; category codes are not guessed.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "PROPOSAL_TEXT.md").write_text(
        """# Proposal Text

Status: **not ready for proposal citation**.

The LUCAS benchmark pipeline is implemented, but no authorised local LUCAS 2015 TOPSOIL data was available, so real-data sample counts and metrics have not been computed.

Required disclaimer for future use:

**The LUCAS benchmark is an independent retrospective public-data evaluation and is not presented as TRAILS4SOIL Living Lab field validation.**
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "results.json").write_text('{"status":"missing_lucas_data","metrics":null}\n', encoding="utf-8")


def write_reports(raw, selected, agri, primary, leakage, results) -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    country_counts = pd.Series(results["country_counts"], name="count").rename_axis("country").reset_index()
    agri_counts = pd.Series(results["agricultural_country_counts"], name="count").rename_axis("country").reset_index()
    soc = primary["_soc"].describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).to_frame("OC_g_kg").reset_index()
    missing = primary.isna().mean().sort_values(ascending=False).head(25).reset_index()
    missing.columns = ["column", "missing_fraction"]

    (DOCS_DIR / "lucas_dataset_audit.md").write_text(
        f"""# LUCAS Dataset Audit

Raw file used: `{results['raw_file_used']}`

SOC column detected: `{results['columns_detected']['soc']}`  
SOC unit: `g kg-1 organic carbon (OC)`  
Raw records: {results['raw_records']}  
Selected-country records: {results['selected_country_records']}  
Primary subset: {results['primary_subset']} ({results['primary_subset_records']} records)

## Selected Countries

{_table(country_counts)}

## Agricultural Subset Counts

Filtering rule: {results['agricultural_subset_rule']}

{_table(agri_counts)}

## SOC Distribution

{_table(soc)}

## Missingness Top 25

{_table(missing)}

## Filtering Rules

1. Detect SOC, country and coordinate columns from authorised LUCAS metadata/table headers.
2. Restrict countries to ES, PT, AT, DE, RO and SI.
3. Remove records with missing SOC or coordinates only for modelling; audit counts retain pre-filter totals.
4. Use agricultural subset only when land-cover/use descriptions are available; category codes are not guessed.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "leakage_audit.md").write_text(
        f"""# Leakage Audit

Primary benchmark rejects SOC-derived fields, point/sample identifiers and same-sample laboratory chemistry/texture variables. Diagnostic-only variables are listed but not used in primary models.

## Candidate Feature Decisions

{_table(leakage)}

## Predictors Used

{', '.join(results['features_used'])}
""",
        encoding="utf-8",
    )
    spatial = pd.DataFrame(results["spatial_holdout"]).T.reset_index().rename(columns={"index": "model"})
    loco = pd.DataFrame(results["leave_one_country_out"]).T.reset_index().rename(columns={"index": "held_out"})
    (DOCS_DIR / "results.md").write_text(
        f"""# Real LUCAS Benchmark Results

The LUCAS benchmark is an independent retrospective public-data evaluation and is not presented as TRAILS4SOIL Living Lab field validation.

## Spatial / Group Hold-Out

{_table(spatial)}

## Leave-One-Country-Out Transfer

{_table(loco)}

## Conformal Prediction

Nominal coverage: {results['spatial_holdout']['conformal']['nominal_coverage']}  
Empirical coverage: {results['spatial_holdout']['conformal']['empirical_coverage']}  
Mean interval width: {results['spatial_holdout']['conformal']['mean_interval_width']} g kg-1  
Median interval width: {results['spatial_holdout']['conformal']['median_interval_width']} g kg-1
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "methodology.md").write_text(
        """# Real LUCAS Benchmark Methodology

The benchmark uses authorised local LUCAS 2015 TOPSOIL records and targets laboratory-measured organic carbon (OC, g kg-1). The primary experiment uses deployable/contextual covariates only: coordinates, country/region, land-cover/use descriptors and ancillary environmental variables if present in the authorised table. Same-sample chemistry, texture and identifiers are excluded.

Validation uses spatial block train/calibration/test partitioning plus leave-one-country-out transfer tests across Spain, Portugal, Austria, Germany, Romania and Slovenia. Split conformal prediction is calibrated on a held-out calibration set and evaluated on the spatial test set.
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "limitations.md").write_text(
        """# Limitations

- This is a retrospective benchmark on public LUCAS observations, not TRAILS4SOIL Living Lab validation.
- Performance depends on which authorised LUCAS ancillary covariates are available locally.
- Agricultural subset derivation depends on official land-cover/use descriptions; category codes are not guessed.
- Conformal coverage is retrospective for this benchmark population and should not be interpreted as regulatory MRV certification.
""",
        encoding="utf-8",
    )
    rf = results["spatial_holdout"]["random_forest"]
    conf = results["spatial_holdout"]["conformal"]
    (DOCS_DIR / "PROPOSAL_TEXT.md").write_text(
        f"""# Proposal Text

Beyond the reproducible synthetic demonstrator, SoilTwin-MRV was retrospectively evaluated using independent laboratory-measured Soil Organic Carbon observations from the European Commission JRC LUCAS 2015 TOPSOIL dataset (DOI `10.2905/JRC.FKE6470`). The primary benchmark used {results['primary_subset_records']} records across Spain, Portugal, Austria, Germany, Romania and Slovenia, with leakage-screened contextual covariates and spatial/group hold-out validation. In the spatial hold-out experiment, the Random Forest model achieved MAE {rf['mae']} g kg-1, RMSE {rf['rmse']} g kg-1 and R2 {rf['r2']}; split conformal prediction targeted 95% nominal coverage and achieved empirical coverage {conf['empirical_coverage']} with mean interval width {conf['mean_interval_width']} g kg-1.

**The LUCAS benchmark is an independent retrospective public-data evaluation and is not presented as TRAILS4SOIL Living Lab field validation.**
""",
        encoding="utf-8",
    )
    (DOCS_DIR / "README.md").write_text(
        f"""# Real-World LUCAS Benchmark

This folder contains reproducibility instructions, audit reports, leakage audit, benchmark results and proposal-ready figures for the retrospective LUCAS 2015 TOPSOIL benchmark.

Official source: European Commission JRC / ESDAC LUCAS 2015 TOPSOIL, DOI `10.2905/JRC.FKE6470`.

Raw LUCAS files are licensed/registration-controlled and are intentionally excluded from the public repository. The benchmark expects an authorised local copy under:

```text
data/external/lucas2015/
```

Re-run the benchmark with:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_benchmark
```

## Current Computed Run

- Raw records: {results['raw_records']}
- Selected-country records: {results['selected_country_records']}
- Primary subset: {results['primary_subset']} ({results['primary_subset_records']} records)
- Spatial hold-out test records: {rf['n']}
- Random Forest MAE/RMSE/R2: {rf['mae']} / {rf['rmse']} / {rf['r2']}
- Split conformal empirical coverage: {conf['empirical_coverage']} at 95% nominal coverage

## Files

- `lucas_dataset_audit.md`: dataset, filtering and country-count audit.
- `leakage_audit.md`: accepted/rejected/diagnostic-only predictor decisions.
- `methodology.md`: modelling and validation protocol.
- `results.md`: benchmark metrics.
- `limitations.md`: interpretation limits and disclaimers.
- `PROPOSAL_TEXT.md`: proposal-ready paragraph with required disclaimer.
- `figures/real-lucas-observed-vs-predicted.png`
- `figures/real-lucas-country-transfer.png`
- `figures/real-lucas-conformal-calibration.png`
""",
        encoding="utf-8",
    )
