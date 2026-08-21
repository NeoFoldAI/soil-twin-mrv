from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "demo"
SEED = 42


def square(lat: float, lon: float, size: float = 0.018) -> dict:
    h = size / 2
    return {
        "type": "Polygon",
        "coordinates": [[
            [lon - h, lat - h],
            [lon + h, lat - h],
            [lon + h, lat + h],
            [lon - h, lat + h],
            [lon - h, lat - h],
        ]],
    }


def main() -> None:
    rng = np.random.default_rng(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    plots = pd.DataFrame([
        ["LL1-ES-01", "LL1-IBERIA", "LL1 Spain / Portugal", "Synthetic demonstration site - Iberia A", 41.62, 1.74, "Wheat", 18.4, "Luvisol", "cover cropping", "cover cropping", "2025-10-01"],
        ["LL1-PT-02", "LL1-IBERIA", "LL1 Spain / Portugal", "Synthetic demonstration site - Iberia B", 38.63, -7.92, "Maize", 14.2, "Cambisol", "conventional tillage", None, None],
        ["LL2-AT-01", "LL2-AUSTRIA", "LL2 Austria", "Synthetic demonstration site - Austria A", 48.21, 15.62, "Wheat", 16.7, "Cambisol", "reduced tillage", "reduced tillage", "2025-03-01"],
        ["LL2-AT-02", "LL2-AUSTRIA", "LL2 Austria", "Synthetic demonstration site - Austria B", 47.82, 16.21, "Barley", 12.9, "Luvisol", "crop rotation", "diverse crop rotation", "2025-02-01"],
        ["LL3-DE-01", "LL3-GERMANY", "LL3 Germany", "Synthetic demonstration site - Germany A", 51.28, 11.35, "Sugar beet", 22.1, "Gleysol", "organic amendment", "compost amendment", "2025-04-01"],
        ["LL3-DE-02", "LL3-GERMANY", "LL3 Germany", "Synthetic demonstration site - Germany B", 52.15, 10.56, "Wheat", 19.6, "Cambisol", "conventional tillage", None, None],
        ["LL4-RO-01", "LL4-ROMANIA", "LL4 Romania", "Synthetic demonstration site - Romania A", 44.42, 26.12, "Maize", 24.8, "Chernozem", "cover cropping", "cover cropping", "2025-11-01"],
        ["LL4-RO-02", "LL4-ROMANIA", "LL4 Romania", "Synthetic demonstration site - Romania B", 46.77, 23.59, "Sunflower", 17.5, "Luvisol", "reduced tillage", "reduced tillage", "2025-05-01"],
        ["LL5-SI-01", "LL5-SLOVENIA", "LL5 Slovenia", "Synthetic demonstration site - Slovenia A", 46.05, 14.50, "Barley", 11.8, "Fluvisol", "organic amendment", "compost amendment", "2025-06-01"],
        ["LL5-SI-02", "LL5-SLOVENIA", "LL5 Slovenia", "Synthetic demonstration site - Slovenia B", 46.23, 15.27, "Sugar beet", 15.0, "Cambisol", "conventional tillage", None, None],
    ], columns=[
        "plot_id", "site_id", "region", "farm_name", "latitude", "longitude", "crop_type", "area_ha",
        "soil_type", "management_practice", "recap_practice", "intervention_date",
    ])
    plots["living_lab_group"] = plots["region"].str.extract(r"(LL\d)")
    plots["site_notice"] = "Synthetic demonstration site - not an actual TRAILS4SOIL experimental farm."
    plots["geometry"] = [square(r.latitude, r.longitude) for r in plots.itertuples()]
    plots.to_json(OUT / "plots.json", orient="records", indent=2, date_format="iso")

    months = pd.date_range("2024-01-01", "2026-08-01", freq="MS")
    soil_offsets = {"Luvisol": 0.08, "Cambisol": -0.04, "Fluvisol": 0.02, "Gleysol": 0.10, "Chernozem": 0.22}
    rows = []
    mrv = []
    for p in plots.itertuples():
        base_soc = rng.uniform(1.7, 3.2) + soil_offsets[p.soil_type]
        base_ndvi = rng.uniform(0.42, 0.64)
        intervention = pd.to_datetime(p.intervention_date) if pd.notna(p.intervention_date) else None
        monthly_gain = 0.006 if p.recap_practice else rng.uniform(-0.001, 0.002)
        if p.management_practice == "organic amendment":
            monthly_gain = 0.008
        last_sample_date = None
        last_observed_soc = base_soc
        cumulative_rain = 0.0
        for i, ts in enumerate(months):
            seasonal = np.sin((ts.month - 3) / 12 * 2 * np.pi)
            post_months = max(0, (ts.year - intervention.year) * 12 + ts.month - intervention.month) if intervention is not None else 0
            soc_true = base_soc + 0.0015 * i + monthly_gain * post_months + rng.normal(0, 0.025)
            ndvi = np.clip(base_ndvi + 0.16 * seasonal + (0.03 if p.recap_practice and post_months > 0 else 0) + rng.normal(0, 0.035), 0.18, 0.86)
            rain = max(0, 45 + 28 * np.cos((ts.month - 1) / 12 * 2 * np.pi) + rng.normal(0, 16))
            temp = 13 + 11 * seasonal + (2 if "Spain" in p.region or "Portugal" in p.region else -2) + rng.normal(0, 1.5)
            moisture = np.clip(0.22 + rain / 260 - max(temp, 0) / 120 + 0.04 * ndvi + rng.normal(0, 0.025), 0.08, 0.55)
            days_since_last = 999 if last_sample_date is None else int((ts - last_sample_date).days)
            months_since_last = min(99, days_since_last // 30)
            months_since_intervention = post_months if intervention is not None else 0
            sampled = (i % rng.integers(5, 8) == 0) or ts in [pd.Timestamp("2026-04-01"), pd.Timestamp("2025-09-01")]
            if rng.random() < 0.08:
                sampled = False
            measured = round(soc_true + rng.normal(0, 0.055), 3) if sampled else None
            event = None
            if intervention is not None and ts == intervention:
                event = f"ReCAP intervention started: {p.recap_practice}"
            elif ts.month in [3, 10] and rng.random() < 0.28:
                event = p.management_practice
            rows.append({
                "plot_id": p.plot_id,
                "timestamp": ts.date().isoformat(),
                "soc_measured": measured,
                "soc_reference": round(soc_true, 3),
                "soil_moisture": round(float(moisture), 3),
                "ndvi": round(float(ndvi), 3),
                "red": round(float(np.clip(0.24 - ndvi * 0.11 + rng.normal(0, 0.01), 0.03, 0.25)), 3),
                "green": round(float(np.clip(0.18 - ndvi * 0.05 + rng.normal(0, 0.01), 0.04, 0.22)), 3),
                "blue": round(float(np.clip(0.13 - ndvi * 0.04 + rng.normal(0, 0.008), 0.03, 0.18)), 3),
                "nir": round(float(np.clip(0.22 + ndvi * 0.33 + rng.normal(0, 0.02), 0.18, 0.62)), 3),
                "swir": round(float(np.clip(0.31 - moisture * 0.22 + rng.normal(0, 0.02), 0.12, 0.38)), 3),
                "precipitation_mm": round(float(rain), 1),
                "air_temperature_c": round(float(temp), 1),
                "soil_temperature_c": round(float(temp - 1.2 + rng.normal(0, 0.8)), 1),
                "last_observed_soc": round(float(last_observed_soc), 3),
                "days_since_last_ground_observation": days_since_last,
                "months_since_baseline": i,
                "months_since_last_measurement": months_since_last,
                "cumulative_precipitation_since_last_sample": round(float(cumulative_rain), 1),
                "intervention_active": 1 if post_months > 0 else 0,
                "months_since_intervention": months_since_intervention,
                "management_event": event,
                "source_type": "synthetic_demo",
                "data_mode": "DEMO",
                "measurement_quality_flag": "observed_lab_demo" if measured is not None else "not_sampled",
            })
            cumulative_rain += rain
            if measured is not None:
                last_sample_date = ts
                last_observed_soc = measured
                cumulative_rain = 0.0
        recent = rows[-1]
        mrv.append({
            "record_id": f"MRV-{p.plot_id}-2026-08",
            "plot_id": p.plot_id,
            "timestamp": "2026-08-01",
            "indicator": "Soil Organic Carbon",
            "value": recent["soc_reference"],
            "unit": "%",
            "method": "AI multimodal estimation",
            "source": "synthetic_demo + model_estimate",
            "model_version": "SOC-RF-v0.2",
            "uncertainty": round(float(rng.uniform(0.10, 0.26)), 3),
            "quality_flag": "demo_synthetic_not_regulatory",
            "confidence": "High" if recent["soc_measured"] else "Moderate",
            "evidence": {
                "ground_observation_available": recent["soc_measured"] is not None,
                "satellite_data": "demo Sentinel-type bands",
                "weather_data": "synthetic monthly weather",
                "management_data": p.management_practice,
            },
        })
    pd.DataFrame(rows).to_csv(OUT / "observations.csv", index=False)
    pd.DataFrame(mrv).to_json(OUT / "mrv_seed.json", orient="records", indent=2)
    db_path = OUT / "soil_twin.sqlite"
    if db_path.exists():
        db_path.unlink()
    print(f"Wrote demo data to {OUT}")


if __name__ == "__main__":
    main()
