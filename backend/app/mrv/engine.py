from __future__ import annotations

import pandas as pd

from app.digital_twin.engine import calibration_status, confidence_from, enriched_observations
from app.ml.soc_model import MODEL_VERSION
from app.services.repository import plots_df


def mrv_records(plot_id: str | None = None) -> list[dict]:
    plot_meta = plots_df()[["plot_id", "site_id", "region", "living_lab_group"]]
    rows = enriched_observations().merge(plot_meta, on="plot_id", how="left")
    rows = rows.sort_values(["plot_id", "timestamp"])
    if plot_id:
        rows = rows[rows["plot_id"] == plot_id]
    out = []
    for r in rows.itertuples():
        plot_rows = rows[rows.plot_id == r.plot_id]
        through_now = plot_rows[plot_rows.timestamp <= r.timestamp]
        cal = calibration_status(through_now)
        has_ground = pd.notna(r.soc_measured)
        value = r.soc_measured if has_ground else r.soc_estimated
        out.append({
            "record_id": f"MRV-{r.plot_id}-{r.timestamp:%Y-%m}",
            "plot_id": r.plot_id,
            "site_id": r.site_id,
            "region": r.region,
            "living_lab_group": r.living_lab_group,
            "timestamp": r.timestamp.date(),
            "indicator": "Soil Organic Carbon",
            "value": round(float(value), 3),
            "unit": "%",
            "method": "Ground SOC observation" if has_ground else "AI model-supported SOC estimate",
            "source": "ground_observation" if has_ground else "satellite_derived + weather + farm_management + model_estimate",
            "model_version": MODEL_VERSION,
            "uncertainty": 0.055 if has_ground else float(r.soc_uncertainty),
            "quality_flag": r.measurement_quality_flag if has_ground else "model_estimate_with_uncertainty",
            "confidence": confidence_from(pd.Series(r._asdict())),
            "evidence": {
                "region": r.region,
                "site": r.site_id,
                "ground_observation_available": bool(has_ground),
                "latest_ground_measurement": None if not has_ground else round(float(r.soc_measured), 3),
                "last_calibration_timestamp": cal["last_ground_measurement_date"],
                "days_since_last_calibration": cal["days_since_last_ground_measurement"],
                "ground_observation_count": cal["ground_observation_count"],
                "calibration_status": cal["calibration_status"],
                "evidence_quality": cal["evidence_quality"],
                "prediction_interval": [round(float(r.soc_lower), 3), round(float(r.soc_upper), 3)],
                "satellite_data": "Demo Sentinel-type bands available",
                "weather_data": "Monthly synthetic weather features available",
                "management_data": r.management_practice,
                "uncertainty_method": "split conformal prediction",
                "traceability_note": "Synthetic demonstrator record, not regulatory-grade MRV certification.",
            },
        })
    return out


def recap_impact() -> list[dict]:
    plots = plots_df()
    obs = enriched_observations()
    results = []
    for p in plots.dropna(subset=["intervention_date"]).itertuples():
        rows = obs[obs.plot_id == p.plot_id]
        intervention = pd.to_datetime(p.intervention_date)
        baseline = rows[rows.timestamp < intervention]["soc_estimated"].mean()
        baseline_ground = rows[(rows.timestamp < intervention) & rows.soc_measured.notna()]
        post = rows[rows.timestamp >= intervention]
        post_ground = post[post.soc_measured.notna()]
        current = rows.sort_values("timestamp").iloc[-1]
        change = float(current.soc_estimated - baseline)
        cal = calibration_status(rows)
        results.append({
            "plot_id": p.plot_id,
            "region": p.region,
            "practice": p.recap_practice,
            "baseline_soc": round(float(baseline), 3),
            "current_estimated_soc": round(float(current.soc_estimated), 3),
            "estimated_delta_soc_pp": round(change, 3),
            "uncertainty": round(float(current.soc_uncertainty), 3),
            "days_since_intervention": int((current.timestamp - intervention).days),
            "baseline_ground_observations": int(len(baseline_ground)),
            "post_intervention_ground_observations": int(len(post_ground)),
            "total_observations": int(len(rows)),
            "data_sufficiency": cal["evidence_quality"]["overall"],
            "ndvi_current": round(float(current.ndvi), 3),
            "soil_moisture_current": round(float(current.soil_moisture), 3),
            "management_events": rows["management_event"].dropna().tail(4).to_list(),
            "label": "Baseline/post-intervention monitoring comparison. This is not causal attribution.",
        })
    return results
