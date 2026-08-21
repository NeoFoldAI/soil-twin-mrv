from __future__ import annotations

import csv
import io
import json
import pandas as pd
import httpx
from fastapi import APIRouter, HTTPException, Query, Response

from app.digital_twin.engine import anchored_feature_row, calibration_status, enriched_observations, twin_history, twin_state
from app.ml.soc_model import model_bundle, predict_with_uncertainty
from app.mrv.engine import mrv_records, recap_impact
from app.schemas.domain import CanonicalObservation, ModelMetrics, NetworkSummary, Plot, TimeSeriesRecord, TwinState, TwinUpdateRequest
from app.services.database import insert_mrv_record, insert_observation, insert_twin_state
from app.services.repository import observations_df, plots_df, reset_cache

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "SoilTwin-MRV API"}


@router.get("/data-mode")
def data_mode():
    return {
        "active_mode": "DEMO",
        "available_modes": ["DEMO", "OPEN DATA"],
        "note": "DEMO uses deterministic synthetic observations. OPEN DATA endpoints ingest external environmental observations only when explicitly requested.",
    }


@router.get("/plots", response_model=list[Plot])
def list_plots():
    return plots_df().to_dict(orient="records")


@router.get("/plots/{plot_id}", response_model=Plot)
def get_plot(plot_id: str):
    rows = plots_df()[plots_df().plot_id == plot_id]
    if rows.empty:
        raise HTTPException(404, "Plot not found")
    return rows.iloc[0].to_dict()


@router.get("/plots/{plot_id}/timeseries", response_model=list[TimeSeriesRecord])
def plot_timeseries(plot_id: str):
    try:
        return twin_history(plot_id)
    except KeyError:
        raise HTTPException(404, "Plot not found") from None


@router.get("/plots/{plot_id}/twin", response_model=TwinState)
def plot_twin(plot_id: str):
    try:
        return twin_state(plot_id)
    except KeyError:
        raise HTTPException(404, "Plot not found") from None


@router.get("/plots/{plot_id}/mrv")
def plot_mrv(plot_id: str):
    records = mrv_records(plot_id)
    if not records:
        raise HTTPException(404, "Plot not found")
    return records


@router.get("/mrv")
def all_mrv():
    return mrv_records()


@router.get("/model/metrics", response_model=ModelMetrics)
def model_metrics():
    return model_bundle()["metrics"]


@router.get("/validation/temporal")
def temporal_validation():
    return model_bundle()["metrics"]["temporal_holdout"]


@router.get("/validation/cross-plot")
def cross_plot_validation():
    return model_bundle()["metrics"]["cross_plot_generalisation"]


@router.get("/network/summary", response_model=NetworkSummary)
def network_summary():
    plots = plots_df()
    obs = observations_df()
    records = mrv_records()
    latest = {}
    for r in records:
        latest[r["plot_id"]] = r
    mean_soc = sum(r["value"] for r in latest.values()) / len(latest)
    recent_cutoff = obs["timestamp"].max() - pd.Timedelta(days=180)
    recent_ground = obs[(obs["timestamp"] >= recent_cutoff) & obs["soc_measured"].notna()]["plot_id"].nunique()
    impacts = recap_impact()
    return {
        "monitored_plots": len(plots),
        "total_area_ha": round(float(plots.area_ha.sum()), 1),
        "plots_with_recent_ground_measurements": recent_ground,
        "mean_soc": round(float(mean_soc), 3),
        "estimated_soc_change_pp": round(sum(i["estimated_delta_soc_pp"] for i in impacts) / len(impacts), 3),
        "active_recap_interventions": len(impacts),
        "dataset_notice": "Demonstrator dataset: synthetic and/or derived from open environmental patterns. Not TRAILS4SOIL experimental data.",
    }


@router.get("/recap/impact")
def recap():
    return recap_impact()


@router.get("/plots/{plot_id}/calibration-status")
def plot_calibration(plot_id: str):
    rows = enriched_observations()
    rows = rows[rows.plot_id == plot_id]
    if rows.empty:
        raise HTTPException(404, "Plot not found")
    return calibration_status(rows)


@router.get("/plots/{plot_id}/provenance")
def plot_provenance(plot_id: str):
    state = twin_state(plot_id)
    return {
        "plot_id": plot_id,
        "evidence_chain": [
            "Input Data",
            "Canonical Observation Layer",
            "Feature Engineering with sparse SOC anchors",
            "SOC Random Forest estimator",
            "Split conformal calibration",
            "Digital Soil Twin state",
            "MRV Record / Export",
        ],
        "ground_observation": state["last_observation"] is not None,
        "latest_ground_sample": state["last_observation"],
        "eo_data": "Demo Sentinel-type features available",
        "weather": "synthetic_demo; optional Open-Meteo ingestion endpoint available",
        "farm_management": "available",
        "model": state["model_version"],
        "uncertainty_method": model_bundle()["metrics"]["uncertainty_method"],
        "digital_twin_update": state["last_twin_update"],
    }


@router.post("/twin/{plot_id}/update")
def update_twin(plot_id: str, update: TwinUpdateRequest):
    plot_rows = plots_df()[plots_df().plot_id == plot_id]
    if plot_rows.empty:
        raise HTTPException(404, "Plot not found")
    payload = update.model_dump()
    row = anchored_feature_row(plot_id, payload)
    pred = predict_with_uncertainty(row).iloc[0]
    observation = row.iloc[0].to_dict()
    observation.update({
        "plot_id": plot_id,
        "timestamp": update.timestamp.isoformat(),
        "soc_measured": update.soc_measured,
        "source_type": update.source_type,
        "data_mode": update.data_mode,
        "measurement_quality_flag": update.measurement_quality_flag,
    })
    observation_id = insert_observation(observation)
    reset_cache()
    state = twin_state(plot_id)
    state_id = insert_twin_state(state)
    latest = mrv_records(plot_id)[-1]
    insert_mrv_record(latest)
    return {
        "message": "Observation persisted; Digital Twin state snapshot and MRV record created.",
        "observation_id": observation_id,
        "state_id": state_id,
        "twin": state,
        "mrv_record": latest,
    }


def _export_records(records: list[dict], fmt: str) -> Response:
    flat = []
    for r in records:
        e = r.get("evidence", {})
        flat.append({
            "site": r.get("site_id"),
            "plot": r["plot_id"],
            "timestamp": r["timestamp"],
            "indicator": r["indicator"],
            "value": r["value"],
            "unit": r["unit"],
            "uncertainty": r["uncertainty"],
            "method": r["method"],
            "source_provenance": r["source"],
            "model_version": r["model_version"],
            "quality_flag": r["quality_flag"],
            "ground_observation_available": e.get("ground_observation_available"),
            "last_calibration_timestamp": e.get("last_calibration_timestamp"),
        })
    if fmt == "json":
        return Response(json.dumps(flat, default=str), media_type="application/json")
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(flat[0].keys()) if flat else [])
    writer.writeheader()
    writer.writerows(flat)
    return Response(output.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=soil-twin-mrv-export.csv"})


@router.get("/plots/{plot_id}/mrv/export")
def plot_mrv_export(plot_id: str, format: str = Query("json", pattern="^(json|csv)$")):
    return _export_records(mrv_records(plot_id), format)


@router.get("/mrv/export")
def mrv_export(format: str = Query("json", pattern="^(json|csv)$")):
    return _export_records(mrv_records(), format)


@router.post("/open-data/weather")
def open_data_weather(plot_id: str, start: str = "2026-07-01", end: str = "2026-08-01"):
    plot_rows = plots_df()[plots_df().plot_id == plot_id]
    if plot_rows.empty:
        raise HTTPException(404, "Plot not found")
    p = plot_rows.iloc[0]
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": float(p.latitude),
        "longitude": float(p.longitude),
        "start_date": start,
        "end_date": end,
        "daily": "temperature_2m_mean,temperature_2m_min,temperature_2m_max,precipitation_sum",
        "timezone": "UTC",
    }
    try:
        res = httpx.get(url, params=params, timeout=12)
        res.raise_for_status()
    except Exception as exc:
        raise HTTPException(502, f"Open-Meteo request failed: {exc}") from exc
    return {"data_mode": "OPEN DATA", "provider": "Open-Meteo archive API", "plot_id": plot_id, "provenance": "Open-Meteo", "payload": res.json()}


@router.get("/schema/canonical", response_model=CanonicalObservation)
def canonical_schema_example():
    return {
        "site_id": "EBS-CAT",
        "plot_id": "ES-03",
        "timestamp": "2026-08-01",
        "indicator": "Soil Organic Carbon",
        "value": 2.48,
        "unit": "%",
        "source_type": "model_estimate",
        "method": "AI multimodal estimation",
        "quality_flag": "model_estimate_with_uncertainty",
        "uncertainty": 0.18,
    }
