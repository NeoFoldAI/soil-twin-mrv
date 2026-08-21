from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, median_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import DOCS_DIR, FIGURE_DIR, SELECTED_COUNTRIES
from .features import accepted_features, add_spatial_blocks


@dataclass
class BenchmarkResult:
    metrics: dict
    predictions: pd.DataFrame
    feature_importance: pd.DataFrame


def metric_dict(y_true, y_pred) -> dict:
    return {
        "n": int(len(y_true)),
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse": round(float(root_mean_squared_error(y_true, y_pred)), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4) if len(y_true) > 1 else None,
        "median_absolute_error": round(float(median_absolute_error(y_true, y_pred)), 4),
        "soc_min": round(float(np.nanmin(y_true)), 4),
        "soc_max": round(float(np.nanmax(y_true)), 4),
    }


def model_pipeline(df: pd.DataFrame, features: list[str], family: str = "rf") -> Pipeline:
    numeric = [c for c in features if pd.api.types.is_numeric_dtype(df[c])]
    categorical = [c for c in features if c not in numeric]
    pre = ColumnTransformer([
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=10))]), categorical),
    ])
    if family == "gb":
        model = GradientBoostingRegressor(random_state=42, n_estimators=180, learning_rate=0.05, max_depth=3)
    else:
        model = RandomForestRegressor(n_estimators=250, min_samples_leaf=3, random_state=42, n_jobs=-1)
    return Pipeline([("pre", pre), ("model", model)])


def aggregate_feature_importance(model: Pipeline, features: list[str]) -> pd.DataFrame:
    estimator = model.named_steps["model"]
    if not hasattr(estimator, "feature_importances_"):
        return pd.DataFrame(columns=["feature", "importance"])
    transformed = model.named_steps["pre"].get_feature_names_out()
    rows = pd.DataFrame({
        "transformed_feature": transformed,
        "importance": estimator.feature_importances_,
    })

    def raw_feature(name: str) -> str:
        stripped = name.split("__", 1)[-1]
        for feature in sorted(features, key=len, reverse=True):
            if stripped == feature or stripped.startswith(f"{feature}_"):
                return feature
        return stripped

    rows["feature"] = rows["transformed_feature"].map(raw_feature)
    return (
        rows.groupby("feature", as_index=False)["importance"]
        .sum()
        .sort_values("importance", ascending=False)
        .assign(importance=lambda d: d["importance"].round(6))
    )


def conformal_radius(y_cal, pred_cal, nominal: float = 0.95) -> float:
    scores = np.abs(np.asarray(y_cal) - np.asarray(pred_cal))
    if len(scores) == 0:
        return float("nan")
    idx = int(np.ceil((len(scores) + 1) * nominal)) - 1
    idx = min(max(idx, 0), len(scores) - 1)
    return float(np.sort(scores)[idx])


def split_train_cal_test(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    grouped = GroupShuffleSplit(n_splits=1, train_size=0.65, random_state=42)
    train_cal_idx, test_idx = next(grouped.split(df, groups=df["_spatial_block"]))
    train_cal = df.iloc[train_cal_idx]
    grouped_cal = GroupShuffleSplit(n_splits=1, train_size=0.75, random_state=43)
    train_rel, cal_rel = next(grouped_cal.split(train_cal, groups=train_cal["_spatial_block"]))
    return train_cal_idx[train_rel], train_cal_idx[cal_rel], test_idx


def evaluate_spatial_holdout(df: pd.DataFrame, features: list[str]) -> BenchmarkResult:
    df = add_spatial_blocks(df).dropna(subset=["_soc", "_lat", "_lon"]).copy()
    train_idx, cal_idx, test_idx = split_train_cal_test(df)
    train, cal, test = df.iloc[train_idx], df.iloc[cal_idx], df.iloc[test_idx]
    y_train, y_cal, y_test = train["_soc"], cal["_soc"], test["_soc"]

    global_median = float(np.median(y_train))
    country_medians = train.groupby("_country")["_soc"].median()
    country_default = global_median
    rf = model_pipeline(df, features, "rf")
    gb = model_pipeline(df, features, "gb")
    rf.fit(train[features], y_train)
    gb.fit(train[features], y_train)
    pred_rf_cal = rf.predict(cal[features])
    radius = conformal_radius(y_cal, pred_rf_cal)
    pred_rf = rf.predict(test[features])
    lower, upper = pred_rf - radius, pred_rf + radius
    pred_country = test["_country"].map(country_medians).fillna(country_default)

    metrics = {
        "global_median": metric_dict(y_test, np.repeat(global_median, len(test))),
        "country_median": metric_dict(y_test, pred_country),
        "random_forest": metric_dict(y_test, pred_rf),
        "gradient_boosting": metric_dict(y_test, gb.predict(test[features])),
        "conformal": {
            "nominal_coverage": 0.95,
            "empirical_coverage": round(float(np.mean((y_test >= lower) & (y_test <= upper))), 4),
            "mean_interval_width": round(float(np.mean(upper - lower)), 4),
            "median_interval_width": round(float(np.median(upper - lower)), 4),
            "calibration_samples": int(len(cal)),
        },
    }
    predictions = pd.DataFrame({
        "country": test["_country"].values,
        "observed_soc": y_test.values,
        "predicted_soc": pred_rf,
        "lower": lower,
        "upper": upper,
    })
    return BenchmarkResult(metrics, predictions, aggregate_feature_importance(rf, features))


def evaluate_leave_one_country_out(df: pd.DataFrame, features: list[str]) -> dict:
    rows = {}
    for code, name in SELECTED_COUNTRIES.items():
        test = df[df["_country"].eq(code)].dropna(subset=["_soc"]).copy()
        train = df[~df["_country"].eq(code)].dropna(subset=["_soc"]).copy()
        if len(test) < 10 or len(train) < 50:
            rows[code] = {"country": name, "n": int(len(test)), "status": "insufficient_samples"}
            continue
        model = model_pipeline(df, features, "rf")
        model.fit(train[features], train["_soc"])
        pred = model.predict(test[features])
        rows[code] = {"country": name, **metric_dict(test["_soc"], pred)}
    valid = [v for v in rows.values() if "mae" in v]
    if valid:
        rows["macro_average"] = {
            "mae": round(float(np.mean([v["mae"] for v in valid])), 4),
            "rmse": round(float(np.mean([v["rmse"] for v in valid])), 4),
            "r2": round(float(np.mean([v["r2"] for v in valid if v["r2"] is not None])), 4),
            "median_absolute_error": round(float(np.mean([v["median_absolute_error"] for v in valid])), 4),
        }
    return rows


def create_figures(spatial: BenchmarkResult, loco: dict, figure_prefix: str = "real-lucas") -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    pred = spatial.predictions
    plt.figure(figsize=(7, 6), dpi=220)
    plt.scatter(pred["observed_soc"], pred["predicted_soc"], s=12, alpha=0.45)
    lo = min(pred["observed_soc"].min(), pred["predicted_soc"].min())
    hi = max(pred["observed_soc"].max(), pred["predicted_soc"].max())
    plt.plot([lo, hi], [lo, hi], color="black", linewidth=1)
    plt.xlabel("Measured LUCAS organic carbon (g kg$^{-1}$)")
    plt.ylabel("Predicted SOC (g kg$^{-1}$)")
    plt.title("Independent retrospective benchmark - LUCAS Soil data")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / f"{figure_prefix}-observed-vs-predicted.png")
    plt.close()

    country_rows = [(k, v) for k, v in loco.items() if isinstance(v, dict) and "mae" in v and k != "macro_average"]
    if country_rows:
        labels = [k for k, _ in country_rows]
        mae = [v["mae"] for _, v in country_rows]
        rmse = [v["rmse"] for _, v in country_rows]
        x = np.arange(len(labels))
        plt.figure(figsize=(8, 4.8), dpi=220)
        plt.bar(x - 0.18, mae, width=0.36, label="MAE")
        plt.bar(x + 0.18, rmse, width=0.36, label="RMSE")
        plt.xticks(x, labels)
        plt.ylabel("SOC error (g kg$^{-1}$)")
        plt.title("Leave-one-country-out transferability")
        plt.legend()
        plt.tight_layout()
        plt.savefig(FIGURE_DIR / f"{figure_prefix}-country-transfer.png")
        plt.close()

    conf = spatial.metrics["conformal"]
    plt.figure(figsize=(5.6, 4.5), dpi=220)
    plt.bar(["Nominal", "Empirical"], [conf["nominal_coverage"], conf["empirical_coverage"]], color=["#94a3b8", "#2563eb"])
    plt.ylim(0, 1)
    plt.ylabel("Coverage")
    plt.title("Split conformal calibration diagnostic")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / f"{figure_prefix}-conformal-calibration.png")
    plt.close()


def run_benchmark(
    df: pd.DataFrame,
    features_override: list[str] | None = None,
    figure_prefix: str = "real-lucas",
) -> tuple[dict, list[str]]:
    features = features_override or accepted_features(df)
    required = ["_lat", "_lon", "_country"]
    features = [f for f in features if f in df.columns and f != "_soc"]
    for r in required:
        if r not in features:
            features.append(r)
    primary = df.dropna(subset=["_soc", "_lat", "_lon"]).copy()
    spatial = evaluate_spatial_holdout(primary, features)
    loco = evaluate_leave_one_country_out(primary, features)
    create_figures(spatial, loco, figure_prefix=figure_prefix)
    results = {
        "status": "computed",
        "soc_unit": "g kg-1 organic carbon, as documented for LUCAS 2015 TOPSOIL OC",
        "features_used": features,
        "spatial_holdout": spatial.metrics,
        "leave_one_country_out": loco,
        "feature_importance": spatial.feature_importance.to_dict(orient="records"),
    }
    return results, features


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
