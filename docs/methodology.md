# Methodology

## Scope

The demonstrator estimates Soil Organic Carbon (SOC) for plot-level monitoring and reporting workflows. It uses synthetic demo data that resembles plausible agricultural and environmental signals but is not TRAILS4SOIL experimental data.

## Data Generation

`scripts/generate_demo_data.py` creates 10 plots across five Living Lab-type regions and monthly records from January 2024 through August 2026. Each record can include:

- SOC ground observation, when sampled
- NDVI and Sentinel-type bands
- soil moisture
- precipitation
- air and soil temperature
- management event
- measurement quality flag
- provenance label

Regenerative/circular agricultural practices are represented through modest post-intervention monitored trajectories with overlapping uncertainty.

## Technical Pipeline

1. Ingestion from synthetic CSV/JSON and optional Open-Meteo weather.
2. Canonical schema mapping.
3. Temporal harmonisation to plot-month records.
4. Leakage-aware feature engineering.
5. Sparse SOC anchoring using only previous ground measurements.
6. Random Forest SOC estimation.
7. Split conformal calibration.
8. Digital Twin state update.
9. MRV record generation.
10. Provenance and evidence-quality scoring.
11. Temporal hold-out validation.
12. Cross-plot validation to show spatial transfer limitations.

## SOC Model

The baseline model is a Random Forest regressor using historical SOC observations, environmental features and sparse-ground-observation anchors. Chronological training/calibration/test splitting is used for conformal uncertainty and temporal validation.

Metrics displayed in the dashboard are labelled as demonstrator metrics. They are not claims of validated TRAILS4SOIL field performance.

## Uncertainty

Uncertainty uses split conformal prediction with an intended 95% nominal coverage level. Empirical coverage on demonstration test data and mean interval width are exposed through `GET /model/metrics`. The dataset is small and synthetic, so this should be interpreted as a transparent demonstrator method rather than calibrated field performance.

## Validation

Temporal hold-out metrics illustrate within-plot monitoring over time. Cross-plot validation uses grouped folds by `plot_id` and is expected to be harder. Worse cross-plot metrics are scientifically useful because they show why real TRAILS4SOIL Living Lab data would be needed for calibration and cross-site validation.

## MRV Interpretation

MRV records preserve:

- value
- timestamp
- method
- source/provenance
- model version
- uncertainty
- quality flag
- evidence

The system visually separates measured SOC from AI estimated SOC and never treats them as equivalent.

## Responsible MRV

SoilTwin-MRV complements rather than replaces ground measurements. AI estimates are reported together with uncertainty, data provenance, model version and observation coverage to support transparent interpretation and verification.
