# SoilTwin-MRV Architecture

SoilTwin-MRV is intentionally modular while remaining simple enough to run locally. The core layers are ingestion, canonical observation mapping, evidence quality, leakage-aware feature engineering, SOC estimation, conformal calibration, Digital Soil Twin state, MRV record creation, evidence-chain inspection, export and dashboard/API delivery.

```mermaid
flowchart TD
  G[Ground Soil Samples] --> C[Canonical Observation Layer]
  EO[Earth Observation] --> C
  W[Weather / Climate] --> C
  F[Farm Management / ReCAP] --> C
  C --> Q[Data Quality Layer]
  Q --> FE[Feature Engineering]
  FE --> ML[SOC ML Estimator]
  ML --> CC[Conformal Calibration]
  CC --> D[Digital Soil Twin]
  D --> M[MRV Engine]
  M --> E[Evidence Chain]
  M --> X[Export]
  E --> A[Dashboard / API]
  X --> A
```

## Backend Modules

- `app.api`: FastAPI routes and OpenAPI surface.
- `app.schemas`: Pydantic domain and canonical observation schemas.
- `app.services`: CSV/JSON repository access for the local demonstrator.
- `app.services.database`: SQLite persistence for observations, twin snapshots and MRV records.
- `app.ml`: baseline SOC model, metrics and uncertainty generation.
- `app.digital_twin`: plot-level state and temporal history.
- `app.mrv`: MRV records, evidence and ReCAP comparison outputs.

## Remote-Sensing Adapter Concept

The current demo uses deterministic Sentinel-type features: red, green, blue, NIR, SWIR and NDVI. A production adapter could map Sentinel-2 Level-2A products or cloud-processed EO features into the canonical schema without changing the Digital Soil Twin or MRV API.

The optional Open-Meteo connector demonstrates operational ingestion of real weather observations without paid credentials. It is intentionally separated from DEMO mode.

## Canonical Observation Schema

```json
{
  "site_id": "",
  "plot_id": "",
  "timestamp": "",
  "indicator": "",
  "value": 0,
  "unit": "",
  "source_type": "",
  "method": "",
  "quality_flag": "",
  "uncertainty": null
}
```

External Living Lab systems can map local soil sample identifiers, EO feature products, farm-management events and weather observations into this structure before feature engineering.
