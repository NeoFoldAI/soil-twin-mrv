# SoilTwin-MRV

**AI-Driven Multimodal Digital Twin for Scalable Soil Carbon Monitoring, Reporting and Verification**

SoilTwin-MRV is an evaluator-ready demonstrator developed by **Neofold AI Ltd.** as a technology concept relevant to the TRAILS4SOIL MRV Open Call. It is not a production agricultural platform and does not claim scientifically validated SOC prediction performance.

## Project Overview

![SoilTwin-MRV project overview](docs/screenshots/soil-twin-mrv-overview.png)

Ground measurements remain the calibration anchor: SoilTwin-MRV uses AI to augment monitoring between sampling events while preserving uncertainty, provenance and MRV traceability.

## What SoilTwin-MRV Demonstrates

- Multimodal environmental-data harmonisation through a canonical observation schema.
- Sparse ground SOC measurements used as Digital Twin calibration anchors.
- Model-supported SOC trajectories between soil sampling events.
- Split conformal uncertainty intervals for SOC estimates.
- Persistent local Digital Twin and MRV history using SQLite.
- MRV traceability with source, method, model version, uncertainty and evidence.
- Five synthetic Living Lab-type regions: LL1 Spain/Portugal, LL2 Austria, LL3 Germany, LL4 Romania and LL5 Slovenia.
- Optional open-data weather ingestion via Open-Meteo, separate from DEMO mode.
- MRV package export as JSON or CSV.

## What It Does NOT Claim

- Field-validated SOC performance.
- Regulatory-grade MRV certification.
- Causal ReCAP attribution.
- Deployment at actual TRAILS4SOIL farms.
- Replacement of laboratory soil measurements.
- AI estimates that are equivalent to ground observations.

Every synthetic site is labelled: **Synthetic demonstration site - not an actual TRAILS4SOIL experimental farm.**

## Architecture

```mermaid
flowchart TD
  G[Ground Soil Samples] --> C[Canonical Observation Layer]
  EO[Earth Observation Features] --> C
  W[Weather / Climate] --> C
  M[Farm Management / ReCAP] --> C
  C --> Q[Data Quality Layer]
  Q --> F[Feature Engineering + SOC Anchors]
  F --> ML[SOC Random Forest Estimator]
  ML --> CP[Split Conformal Calibration]
  CP --> T[Digital Soil Twin]
  T --> R[MRV Engine]
  R --> E[Evidence Chain]
  R --> X[JSON / CSV Export]
  E --> UI[Dashboard / API]
  X --> UI
```

## Installation

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
cd frontend
npm install
```

## Generate Demo Data

```bash
.venv/bin/python scripts/generate_demo_data.py
```

This creates deterministic synthetic data in `data/demo/` and resets the local demo SQLite database.

## Run Backend

```bash
PYTHONPATH=backend .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

OpenAPI docs: `http://127.0.0.1:8001/docs`

## Run Frontend

```bash
cd frontend
VITE_API_BASE=http://127.0.0.1:8001 npm run dev
```

Dashboard: `http://localhost:5173`

## API Highlights

- `GET /plots`
- `GET /plots/{plot_id}/twin`
- `POST /twin/{plot_id}/update`
- `GET /plots/{plot_id}/calibration-status`
- `GET /plots/{plot_id}/provenance`
- `GET /mrv/export?format=json`
- `GET /mrv/export?format=csv`
- `GET /model/metrics`
- `GET /validation/temporal`
- `GET /validation/cross-plot`
- `POST /open-data/weather`

## Real-World LUCAS Benchmark

The repository includes a reproducible retrospective benchmark pipeline for the European Commission JRC / ESDAC **LUCAS 2015 TOPSOIL** dataset, DOI `10.2905/JRC.FKE6470`.

Raw LUCAS files require registration/licensing and are not redistributed in this public repository. Place an authorised local copy under:

```text
data/external/lucas2015/
```

Then run:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_benchmark
```

This context-only run is frozen as **B0** (`R2 = 0.3515`). If the official LUCAS 2015 ancillary environmental CSV is also present, run B1:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_environmental_benchmark
```

B1 joins ancillary variables by the official `Point_ID` / `POI` key and uses only deployment-available environmental/contextual covariates. Results are written under `docs/real_benchmark/`, with B0 preserved in `docs/real_benchmark/b0_context_only/` and B1 in `docs/real_benchmark/b1_environmental/`. If the raw LUCAS dataset is absent, the script writes explicit pending/missing-data reports and does not fabricate metrics.

B2 performs nested spatial model, feature-family and target-transformation selection using only the frozen training partition, then evaluates once on the unchanged outer spatial test set:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_b2_spatial_robust
```

B2 results live in `docs/real_benchmark/b2_spatial_robust/`.

## Model and Uncertainty

Model version: `SOC-RF-v0.2`

The SOC estimator is a Random Forest using EO-type bands, NDVI, weather, soil moisture, crop/soil/management metadata and leakage-safe sparse-ground-observation anchors:

- `last_observed_soc`
- `days_since_last_ground_observation`
- `months_since_last_measurement`
- `cumulative_precipitation_since_last_sample`
- `intervention_active`
- `months_since_intervention`

Uncertainty uses split conformal prediction with chronological training, calibration and test periods. The dashboard reports nominal coverage, empirical demonstration-test coverage and mean interval width.

## Screenshot Workflow

Capture screenshots into `docs/screenshots/`:

1. Network Overview
2. Digital Soil Twin
3. MRV Explorer
4. ReCAP Monitoring
5. Model & Data Quality
6. Multi-Site Scalability
7. Evidence Chain on the Digital Soil Twin page

## Demonstrator Screenshots

The proposal-ready screenshot set is available in [`docs/screenshots/proposal/`](docs/screenshots/proposal/), with captions and figure-selection notes for the TRAILS4SOIL MRV provider proposal.

![Digital Soil Twin demonstrator](docs/screenshots/proposal/01-digital-soil-twin.png)

![Traceable MRV evidence view](docs/screenshots/proposal/03-mrv-evidence-chain.png)

## Docker

```bash
docker compose up
```

Backend: `http://127.0.0.1:8001`  
Frontend: `http://localhost:5173`

## Disclaimer

This demonstrator was developed as a technology concept/prototype relevant to the TRAILS4SOIL MRV Open Call. It does not state or imply that Neofold AI Ltd. is affiliated with, funded by, or endorsed by TRAILS4SOIL.
