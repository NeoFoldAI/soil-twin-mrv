from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from app.ml.soc_model import MODEL_VERSION, predict_with_uncertainty
from app.services.repository import observations_df, plots_df


def enriched_observations() -> pd.DataFrame:
    obs = observations_df()
    obs = obs.drop(columns=[c for c in ["soil_type", "management_practice", "crop_type"] if c in obs.columns])
    obs = obs.merge(
        plots_df()[["plot_id", "soil_type", "management_practice", "crop_type"]],
        on="plot_id",
        how="left",
    )
    obs["month"] = obs["timestamp"].dt.month
    pred = predict_with_uncertainty(obs)
    return pd.concat([obs.reset_index(drop=True), pred], axis=1)


def confidence_from(row: pd.Series) -> str:
    if row["soc_uncertainty"] <= 0.16 and pd.notna(row.get("soc_measured")):
        return "High"
    if row["soc_uncertainty"] <= 0.28:
        return "Moderate"
    return "Exploratory"


def calibration_status(rows: pd.DataFrame) -> dict:
    latest = rows.sort_values("timestamp").iloc[-1]
    measured = rows.dropna(subset=["soc_measured"])
    weather_cols = ["precipitation_mm", "air_temperature_c", "soil_temperature_c"]
    eo_cols = ["red", "green", "blue", "nir", "swir", "ndvi"]
    if measured.empty:
        status = "Uncalibrated"
        last_date = None
        days = None
    else:
        last_date = measured.iloc[-1]["timestamp"]
        days = int((latest["timestamp"] - last_date).days)
        if len(measured) < 2:
            status = "Sparse"
        elif days <= 180:
            status = "Recent"
        elif days <= 365:
            status = "Aging"
        else:
            status = "Sparse"
    weather = float(rows[weather_cols].notna().mean().mean())
    eo = float(rows[eo_cols].notna().mean().mean())
    management = float(rows["management_practice"].notna().mean())
    ground = min(1.0, len(measured) / 4)
    recency = 0.0 if days is None else max(0.0, 1 - days / 540)
    completeness = round(float((weather + eo + management + ground + recency) / 5), 3)
    quality = "High" if completeness >= 0.82 and status == "Recent" else "Moderate" if completeness >= 0.62 else "Exploratory"
    return {
        "last_ground_measurement_date": None if last_date is None else last_date.date(),
        "days_since_last_ground_measurement": days,
        "ground_observation_count": int(len(measured)),
        "data_completeness": completeness,
        "calibration_status": status,
        "evidence_quality": {
            "label": "Demonstrator evidence-quality indicator",
            "overall": quality,
            "ground_calibration": status,
            "weather_coverage": round(weather, 3),
            "eo_coverage": round(eo, 3),
            "management_records": "Available" if management > 0.95 else "Partial",
        },
    }


def twin_state(plot_id: str) -> dict:
    df = enriched_observations()
    rows = df[df["plot_id"] == plot_id].sort_values("timestamp")
    if rows.empty:
        raise KeyError(plot_id)
    latest = rows.iloc[-1]
    measured = rows.dropna(subset=["soc_measured"])
    cal = calibration_status(rows)
    provenance = ["satellite_derived", "weather", "farm_management", "model_estimate", "synthetic_demo"]
    if not measured.empty:
        provenance.insert(0, "ground_observation")
    return {
        "plot_id": plot_id,
        "current_soc": float(latest["soc_measured"] if pd.notna(latest["soc_measured"]) else latest["soc_estimated"]),
        "soc_uncertainty": float(latest["soc_uncertainty"]),
        "soc_lower": float(latest["soc_lower"]),
        "soc_upper": float(latest["soc_upper"]),
        "soil_moisture": float(latest["soil_moisture"]),
        "ndvi": float(latest["ndvi"]),
        "management_state": str(latest["management_practice"]),
        "last_observation": None if measured.empty else measured.iloc[-1]["timestamp"].date(),
        "days_since_last_ground_observation": cal["days_since_last_ground_measurement"],
        "ground_observation_count": cal["ground_observation_count"],
        "data_completeness": cal["data_completeness"],
        "calibration_status": cal["calibration_status"],
        "evidence_quality": cal["evidence_quality"],
        "last_twin_update": datetime.now(timezone.utc),
        "data_quality": "ground-supported" if not measured.empty else "model-estimated",
        "confidence": confidence_from(latest),
        "provenance": provenance,
        "model_version": MODEL_VERSION,
    }


def twin_history(plot_id: str) -> list[dict]:
    rows = enriched_observations()
    rows = rows[rows["plot_id"] == plot_id].sort_values("timestamp")
    return rows[[
        "plot_id", "timestamp", "soc_measured", "soc_estimated", "soc_lower", "soc_upper",
        "soil_moisture", "ndvi", "precipitation_mm", "air_temperature_c", "soil_temperature_c",
        "last_observed_soc", "days_since_last_ground_observation", "months_since_baseline",
        "months_since_last_measurement", "cumulative_precipitation_since_last_sample",
        "intervention_active", "months_since_intervention",
        "management_event", "source_type", "data_mode", "measurement_quality_flag",
    ]].replace({float("nan"): None}).to_dict(orient="records")


def anchored_feature_row(plot_id: str, payload: dict) -> pd.DataFrame:
    plots = plots_df()
    plot = plots[plots.plot_id == plot_id].iloc[0]
    history = observations_df()
    rows = history[history.plot_id == plot_id].sort_values("timestamp")
    latest = rows.iloc[-1].copy()
    for key, value in payload.items():
        if value is not None:
            latest[key] = value
    timestamp = pd.to_datetime(payload["timestamp"])
    latest["plot_id"] = plot_id
    latest["timestamp"] = timestamp
    measured = rows[rows["timestamp"] < timestamp].dropna(subset=["soc_measured"])
    baseline_date = rows["timestamp"].min()
    if measured.empty:
        latest["last_observed_soc"] = rows["last_observed_soc"].iloc[0]
        latest["days_since_last_ground_observation"] = 999
        latest["months_since_last_measurement"] = 99
    else:
        last = measured.iloc[-1]
        latest["last_observed_soc"] = last["soc_measured"]
        latest["days_since_last_ground_observation"] = int((timestamp - last["timestamp"]).days)
        latest["months_since_last_measurement"] = int((timestamp - last["timestamp"]).days // 30)
    latest["months_since_baseline"] = int((timestamp.year - baseline_date.year) * 12 + timestamp.month - baseline_date.month)
    recent_rain = rows[(rows["timestamp"] > (measured.iloc[-1]["timestamp"] if not measured.empty else baseline_date)) & (rows["timestamp"] < timestamp)]
    latest["cumulative_precipitation_since_last_sample"] = float(recent_rain["precipitation_mm"].sum())
    intervention = pd.to_datetime(plot.get("intervention_date")) if pd.notna(plot.get("intervention_date")) else None
    if intervention is not None:
        latest["intervention_active"] = int(timestamp >= intervention)
        latest["months_since_intervention"] = max(0, int((timestamp.year - intervention.year) * 12 + timestamp.month - intervention.month))
    else:
        latest["intervention_active"] = 0
        latest["months_since_intervention"] = 0
    latest["soil_type"] = plot.soil_type
    latest["management_practice"] = plot.management_practice
    latest["crop_type"] = plot.crop_type
    latest["month"] = timestamp.month
    return latest.to_frame().T
