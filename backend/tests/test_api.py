import os
from pathlib import Path

os.environ["SOILTWIN_DB_PATH"] = "data/demo/test_soil_twin.sqlite"
db = Path(os.environ["SOILTWIN_DB_PATH"])
if db.exists():
    db.unlink()

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.repository import observations_df, reset_cache  # noqa: E402

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_plot_retrieval_and_living_lab_regions():
    plots = client.get("/plots").json()
    assert len(plots) == 10
    assert {p["living_lab_group"] for p in plots} == {"LL1", "LL2", "LL3", "LL4", "LL5"}
    assert "Synthetic demonstration site" in plots[0]["site_notice"]


def test_no_temporal_leakage_in_anchor_features():
    obs = observations_df().sort_values(["plot_id", "timestamp"])
    measured = obs[obs["soc_measured"].notna()]
    later_measured = measured.groupby("plot_id").tail(3)
    assert (later_measured["days_since_last_ground_observation"] > 0).all()
    assert not (later_measured["last_observed_soc"].round(3) == later_measured["soc_measured"].round(3)).all()


def test_conformal_interval_and_validation_metrics():
    metrics = client.get("/model/metrics").json()
    assert metrics["model_version"] == "SOC-RF-v0.2"
    assert metrics["uncertainty_method"] == "split conformal prediction"
    assert metrics["nominal_coverage"] == 0.95
    assert 0 <= metrics["empirical_coverage"] <= 1
    assert metrics["mean_interval_width"] > 0
    assert "cross_plot_generalisation" in metrics


def test_model_inference_uncertainty_and_calibration_status():
    records = client.get("/plots/LL1-ES-01/timeseries").json()
    latest = records[-1]
    assert latest["soc_estimated"] is not None
    assert latest["soc_lower"] < latest["soc_upper"]
    cal = client.get("/plots/LL1-ES-01/calibration-status").json()
    assert cal["calibration_status"] in {"Recent", "Aging", "Sparse", "Uncalibrated"}
    assert "evidence_quality" in cal


def test_mrv_record_provenance_and_exports():
    records = client.get("/plots/LL4-RO-01/mrv").json()
    assert records
    assert records[-1]["model_version"] == "SOC-RF-v0.2"
    assert "uncertainty_method" in records[-1]["evidence"]
    assert client.get("/plots/LL4-RO-01/mrv/export?format=json").status_code == 200
    csv_res = client.get("/mrv/export?format=csv")
    assert csv_res.status_code == 200
    assert "last_calibration_timestamp" in csv_res.text


def test_digital_twin_update_persistence_and_mrv_creation():
    res = client.post(
        "/twin/LL1-ES-01/update",
        json={"timestamp": "2026-09-01", "soc_measured": 2.7, "ndvi": 0.62, "soil_moisture": 0.24},
    )
    assert res.status_code == 200
    payload = res.json()
    assert payload["observation_id"] > 0
    assert payload["state_id"] > 0
    assert payload["mrv_record"]["timestamp"] == "2026-09-01"

    reset_cache()
    twin = client.get("/plots/LL1-ES-01/twin").json()
    assert twin["last_observation"] == "2026-09-01"
    assert twin["current_soc"] == 2.7


def test_provenance_and_validation_endpoints():
    prov = client.get("/plots/LL1-ES-01/provenance").json()
    assert "Split conformal calibration" in prov["evidence_chain"]
    assert client.get("/validation/temporal").json()["mae"] >= 0
    assert client.get("/validation/cross-plot").json()["mae"] >= 0
    assert client.get("/data-mode").json()["active_mode"] == "DEMO"
