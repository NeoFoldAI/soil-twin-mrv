from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.services.repository import observations_df, plots_df

MODEL_VERSION = "SOC-RF-v0.2"
NOMINAL_COVERAGE = 0.95
FEATURES = [
    "ndvi", "soil_moisture", "precipitation_mm", "air_temperature_c", "soil_temperature_c",
    "red", "green", "blue", "nir", "swir", "month",
    "last_observed_soc", "days_since_last_ground_observation", "months_since_baseline",
    "months_since_last_measurement", "cumulative_precipitation_since_last_sample",
    "intervention_active", "months_since_intervention",
    "soil_type", "management_practice", "crop_type",
]


def _training_table() -> pd.DataFrame:
    obs = observations_df().merge(
        plots_df()[["plot_id", "soil_type", "management_practice", "crop_type"]],
        on="plot_id",
        how="left",
    )
    obs["month"] = obs["timestamp"].dt.month
    obs = obs.sort_values(["plot_id", "timestamp"])
    train = obs.dropna(subset=["soc_measured"]).copy()
    train["target"] = train["soc_measured"]
    return train


def _pipeline() -> Pipeline:
    categorical = ["soil_type", "management_practice", "crop_type"]
    numeric = [f for f in FEATURES if f not in categorical]
    pre = ColumnTransformer([
        ("num", "passthrough", numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ])
    return Pipeline([
        ("preprocess", pre),
        ("rf", RandomForestRegressor(n_estimators=220, min_samples_leaf=2, random_state=7)),
    ])


def _metrics(y_true, preds) -> dict[str, float]:
    return {
        "mae": round(float(mean_absolute_error(y_true, preds)), 3),
        "rmse": round(float(root_mean_squared_error(y_true, preds)), 3),
        "r2": round(float(r2_score(y_true, preds)), 3) if len(y_true) > 1 else 0.0,
    }


@lru_cache
def model_bundle() -> dict:
    train = _training_table()
    q1, q2 = train["timestamp"].quantile([0.62, 0.82])
    train_df = train[train["timestamp"] <= q1]
    cal_df = train[(train["timestamp"] > q1) & (train["timestamp"] <= q2)]
    test_df = train[train["timestamp"] > q2]
    if len(cal_df) < 6 or len(test_df) < 6:
        n = len(train)
        train_df = train.iloc[: max(8, int(n * 0.6))]
        cal_df = train.iloc[int(n * 0.6): int(n * 0.8)]
        test_df = train.iloc[int(n * 0.8):]

    model = _pipeline()
    model.fit(train_df[FEATURES], train_df["target"])
    cal_preds = model.predict(cal_df[FEATURES])
    nonconformity = np.abs(cal_df["target"].to_numpy() - cal_preds)
    q_index = int(np.ceil((len(nonconformity) + 1) * NOMINAL_COVERAGE)) - 1
    q_index = min(max(q_index, 0), len(nonconformity) - 1)
    conformal_radius = float(np.sort(nonconformity)[q_index])
    preds = model.predict(test_df[FEATURES])
    lower = preds - conformal_radius
    upper = preds + conformal_radius
    empirical_coverage = float(np.mean((test_df["target"].to_numpy() >= lower) & (test_df["target"].to_numpy() <= upper)))
    temporal_metrics = _metrics(test_df["target"], preds)
    cross = cross_plot_validation(train)
    metrics = {
        "model_version": MODEL_VERSION,
        **temporal_metrics,
        "training_period": f"{train_df['timestamp'].min().date()} to {train_df['timestamp'].max().date()}",
        "validation_note": "Demonstrator validation metrics; not TRAILS4SOIL validated field performance.",
        "uncertainty_method": "split conformal prediction",
        "nominal_coverage": NOMINAL_COVERAGE,
        "empirical_coverage": round(empirical_coverage, 3),
        "mean_interval_width": round(float(np.mean(upper - lower)), 3),
        "conformal_radius": round(conformal_radius, 3),
        "temporal_holdout": temporal_metrics,
        "cross_plot_generalisation": cross,
        "features": FEATURES,
    }
    names = model.named_steps["preprocess"].get_feature_names_out()
    imps = model.named_steps["rf"].feature_importances_
    top = sorted(zip(names, imps), key=lambda x: x[1], reverse=True)[:10]
    metrics["feature_importance"] = [{"feature": n.replace("num__", "").replace("cat__", ""), "importance": round(float(v), 3)} for n, v in top]
    return {"model": model, "metrics": metrics, "conformal_radius": conformal_radius}


def cross_plot_validation(train: pd.DataFrame) -> dict[str, float]:
    groups = train["plot_id"].to_numpy()
    unique_groups = np.unique(groups)
    if len(unique_groups) < 3:
        return {"mae": 0.0, "rmse": 0.0, "r2": 0.0}
    gkf = GroupKFold(n_splits=min(5, len(unique_groups)))
    y_true, y_pred = [], []
    for train_idx, test_idx in gkf.split(train[FEATURES], train["target"], groups):
        model = _pipeline()
        model.fit(train.iloc[train_idx][FEATURES], train.iloc[train_idx]["target"])
        preds = model.predict(train.iloc[test_idx][FEATURES])
        y_true.extend(train.iloc[test_idx]["target"].to_list())
        y_pred.extend(preds.tolist())
    return _metrics(y_true, y_pred)


def predict_with_uncertainty(rows: pd.DataFrame) -> pd.DataFrame:
    bundle = model_bundle()
    model: Pipeline = bundle["model"]
    point = model.predict(rows[FEATURES])
    radius = bundle["conformal_radius"]
    lower = point - radius
    upper = point + radius
    return pd.DataFrame({
        "soc_estimated": np.round(point, 3),
        "soc_lower": np.round(lower, 3),
        "soc_upper": np.round(upper, 3),
        "soc_uncertainty": np.round((upper - lower) / 2, 3),
    })
