from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, median_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

from .config import (
    B0_CONTEXT_FEATURES,
    B1_ENVIRONMENTAL_FEATURES,
    B2_DOCS_DIR,
    BIOCLIM_FEATURES,
    DOCS_DIR,
    FIGURE_DIR,
    SELECTED_COUNTRIES,
)
from .evaluate import aggregate_feature_importance, conformal_radius, metric_dict, split_train_cal_test, write_json
from .features import add_spatial_blocks

CLIMATE_CORE = ["BIO1", "BIO4", "BIO5", "BIO6", "BIO12", "BIO15", "BIO16", "BIO17"]
TOPOGRAPHY = ["Elevation_ancillary", "Slope", "Aspect_sin", "Aspect_cos"]
ENVIRONMENTAL_CORE = [*TOPOGRAPHY, *CLIMATE_CORE, "Soil_Group", "Soil_Code", "BioGeo"]

BIOCLIM_DEFINITIONS = {
    "BIO1": "Annual mean temperature",
    "BIO4": "Temperature seasonality",
    "BIO5": "Maximum temperature of warmest month",
    "BIO6": "Minimum temperature of coldest month",
    "BIO12": "Annual precipitation",
    "BIO15": "Precipitation seasonality",
    "BIO16": "Precipitation of wettest quarter",
    "BIO17": "Precipitation of driest quarter",
}


@dataclass(frozen=True)
class Candidate:
    feature_family: str
    model_family: str
    target: str
    params: dict[str, Any]


def available_features(df: pd.DataFrame, requested: list[str]) -> list[str]:
    return [feature for feature in requested if feature in df.columns and df[feature].nunique(dropna=True) > 1]


def feature_families(df: pd.DataFrame) -> dict[str, list[str]]:
    b0 = available_features(df, B0_CONTEXT_FEATURES)
    full_b1 = available_features(df, [*B0_CONTEXT_FEATURES, *B1_ENVIRONMENTAL_FEATURES])
    families = {
        "F0_context_baseline": b0,
        "F1_topography": available_features(df, [*B0_CONTEXT_FEATURES, *TOPOGRAPHY]),
        "F2_climate_core": available_features(df, [*B0_CONTEXT_FEATURES, *CLIMATE_CORE]),
        "F3_topography_climate_core": available_features(df, [*B0_CONTEXT_FEATURES, *TOPOGRAPHY, *CLIMATE_CORE]),
        "F4_environmental_core": available_features(df, [*B0_CONTEXT_FEATURES, *ENVIRONMENTAL_CORE]),
        "F5_full_b1": full_b1,
    }
    return families


def preprocessing(df: pd.DataFrame, features: list[str], model_family: str) -> ColumnTransformer:
    numeric = [c for c in features if pd.api.types.is_numeric_dtype(df[c])]
    categorical = [c for c in features if c not in numeric]
    if model_family == "hist_gradient_boosting":
        return ColumnTransformer([
            ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
            ("cat", Pipeline([
                ("impute", SimpleImputer(strategy="most_frequent")),
                ("ordinal", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)),
            ]), categorical),
        ])
    return ColumnTransformer([
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
        ("cat", Pipeline([
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=10)),
        ]), categorical),
    ])


def estimator(model_family: str, params: dict[str, Any]):
    if model_family == "random_forest":
        return RandomForestRegressor(random_state=42, n_jobs=-1, **params)
    if model_family == "extra_trees":
        return ExtraTreesRegressor(random_state=42, n_jobs=-1, **params)
    if model_family == "hist_gradient_boosting":
        return HistGradientBoostingRegressor(random_state=42, **params)
    raise ValueError(f"Unknown model family: {model_family}")


def candidate_pipeline(df: pd.DataFrame, features: list[str], candidate: Candidate) -> Pipeline | TransformedTargetRegressor:
    base = Pipeline([
        ("pre", preprocessing(df, features, candidate.model_family)),
        ("model", estimator(candidate.model_family, candidate.params)),
    ])
    if candidate.target == "log1p":
        return TransformedTargetRegressor(regressor=base, func=np.log1p, inverse_func=np.expm1, check_inverse=False)
    return base


def candidate_grid(families: dict[str, list[str]]) -> list[Candidate]:
    model_grids = {
        "random_forest": [
            {"n_estimators": n, "max_depth": depth, "min_samples_leaf": leaf, "max_features": mf}
            for n, depth, leaf, mf in product([180], [None, 12], [3, 8], ["sqrt"])
        ],
        "extra_trees": [
            {"n_estimators": n, "max_depth": depth, "min_samples_leaf": leaf, "max_features": mf}
            for n, depth, leaf, mf in product([220], [None, 12], [3, 8], ["sqrt"])
        ],
        "hist_gradient_boosting": [
            {"max_iter": 180, "learning_rate": lr, "max_leaf_nodes": leaves, "l2_regularization": 0.1}
            for lr, leaves in product([0.04, 0.08], [15, 31])
        ],
    }
    rows = []
    for family in families:
        for model_family, grid in model_grids.items():
            for target in ["raw", "log1p"]:
                for params in grid:
                    rows.append(Candidate(family, model_family, target, params))
    return rows


def score_candidate(candidate: Candidate, df: pd.DataFrame, features: list[str], cv_splits: int = 3) -> dict[str, Any]:
    groups = df["_spatial_block"].astype(str)
    n_splits = min(cv_splits, groups.nunique())
    splitter = GroupKFold(n_splits=n_splits)
    fold_metrics = []
    for fold, (train_idx, valid_idx) in enumerate(splitter.split(df, groups=groups), start=1):
        train = df.iloc[train_idx]
        valid = df.iloc[valid_idx]
        model = candidate_pipeline(df, features, candidate)
        model.fit(train[features], train["_soc"])
        pred = np.clip(model.predict(valid[features]), 0, None)
        fold_metrics.append({"fold": fold, **metric_dict(valid["_soc"], pred)})
    avg = pd.DataFrame(fold_metrics).drop(columns=["fold"]).mean(numeric_only=True).to_dict()
    return {
        "feature_family": candidate.feature_family,
        "model_family": candidate.model_family,
        "target": candidate.target,
        "params": candidate.params,
        "features": features,
        "fold_metrics": fold_metrics,
        "mean_mae": round(float(avg["mae"]), 4),
        "mean_rmse": round(float(avg["rmse"]), 4),
        "mean_r2": round(float(avg["r2"]), 4),
        "mean_median_absolute_error": round(float(avg["median_absolute_error"]), 4),
    }


def select_candidate(cv_results: list[dict[str, Any]]) -> dict[str, Any]:
    ranked = sorted(cv_results, key=lambda row: (row["mean_rmse"], row["mean_mae"], -row["mean_r2"]))
    best = ranked[0]
    return {**best, "selection_rule": "Minimum inner spatial-CV RMSE, tie-broken by MAE then R2."}


def fit_final_model(df: pd.DataFrame, train_idx: np.ndarray, selected: dict[str, Any]):
    candidate = Candidate(selected["feature_family"], selected["model_family"], selected["target"], selected["params"])
    features = selected["features"]
    train = df.iloc[train_idx]
    model = candidate_pipeline(df, features, candidate)
    model.fit(train[features], train["_soc"])
    return model


def predict(model, frame: pd.DataFrame, features: list[str]) -> np.ndarray:
    return np.clip(np.asarray(model.predict(frame[features])), 0, None)


def final_feature_importance(model, features: list[str]) -> pd.DataFrame:
    if isinstance(model, TransformedTargetRegressor):
        model = model.regressor_
    if isinstance(model, Pipeline):
        return aggregate_feature_importance(model, features)
    return pd.DataFrame(columns=["feature", "importance"])


def evaluate_final(df: pd.DataFrame, selected: dict[str, Any]) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    train_idx, cal_idx, test_idx = split_train_cal_test(df)
    train, cal, test = df.iloc[train_idx], df.iloc[cal_idx], df.iloc[test_idx]
    features = selected["features"]
    model = fit_final_model(df, train_idx, selected)
    pred_cal = predict(model, cal, features)
    radius = conformal_radius(cal["_soc"], pred_cal)
    pred_test = predict(model, test, features)
    lower, upper = pred_test - radius, pred_test + radius
    metrics = {
        **metric_dict(test["_soc"], pred_test),
        "conformal": {
            "nominal_coverage": 0.95,
            "empirical_coverage": round(float(np.mean((test["_soc"] >= lower) & (test["_soc"] <= upper))), 4),
            "mean_interval_width": round(float(np.mean(upper - lower)), 4),
            "median_interval_width": round(float(np.median(upper - lower)), 4),
            "calibration_samples": int(len(cal)),
        },
        "outer_split": {"train_n": int(len(train)), "calibration_n": int(len(cal)), "test_n": int(len(test))},
    }
    predictions = test[["_country", "_land_cover", "Soil_Group", "_soc"]].copy()
    predictions["predicted_soc"] = pred_test
    predictions["lower"] = lower
    predictions["upper"] = upper
    return metrics, predictions, final_feature_importance(model, features)


def evaluate_loco(df: pd.DataFrame, selected: dict[str, Any]) -> dict[str, Any]:
    rows = {}
    features = selected["features"]
    for code, name in SELECTED_COUNTRIES.items():
        test = df[df["_country"].eq(code)].dropna(subset=["_soc"]).copy()
        train = df[~df["_country"].eq(code)].dropna(subset=["_soc"]).copy()
        if len(test) < 10 or len(train) < 50:
            rows[code] = {"country": name, "n": int(len(test)), "status": "insufficient_samples"}
            continue
        candidate = Candidate(selected["feature_family"], selected["model_family"], selected["target"], selected["params"])
        model = candidate_pipeline(df, features, candidate)
        model.fit(train[features], train["_soc"])
        pred = predict(model, test, features)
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


def redundancy_audit(train: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    numeric = [c for c in [*TOPOGRAPHY, *BIOCLIM_FEATURES] if c in train.columns]
    corr = train[numeric].corr(numeric_only=True).abs()
    rows = []
    for i, left in enumerate(numeric):
        for right in numeric[i + 1:]:
            value = corr.loc[left, right]
            if pd.notna(value) and value >= 0.85:
                rows.append({"feature_a": left, "feature_b": right, "abs_correlation": round(float(value), 4)})
    pairs = pd.DataFrame(rows).sort_values("abs_correlation", ascending=False) if rows else pd.DataFrame(columns=["feature_a", "feature_b", "abs_correlation"])
    return corr.round(3), pairs


def stratified_diagnostics(predictions: pd.DataFrame, train: pd.DataFrame) -> dict[str, list[dict[str, Any]]]:
    q_low, q_high = train["_soc"].quantile([0.33, 0.66])
    pred = predictions.copy()
    pred["soc_range"] = pd.cut(
        pred["_soc"],
        bins=[-np.inf, q_low, q_high, np.inf],
        labels=["lower_SOC", "medium_SOC", "high_SOC"],
    )
    diagnostics: dict[str, list[dict[str, Any]]] = {}
    for name, col, min_n in [
        ("soc_range", "soc_range", 1),
        ("country", "_country", 1),
        ("land_cover", "_land_cover", 20),
        ("soil_group", "Soil_Group", 20),
    ]:
        rows = []
        for value, group in pred.groupby(col, dropna=False, observed=True):
            if len(group) < min_n:
                continue
            rows.append({"group": str(value), **metric_dict(group["_soc"], group["predicted_soc"])})
        diagnostics[name] = rows
    diagnostics["soc_range_thresholds"] = [{"lower_medium": round(float(q_low), 4), "medium_high": round(float(q_high), 4)}]
    return diagnostics


def load_frozen_results() -> tuple[dict, dict]:
    b0 = json.loads((DOCS_DIR / "b0_context_only" / "results.json").read_text(encoding="utf-8"))
    b1 = json.loads((DOCS_DIR / "b1_environmental" / "results.json").read_text(encoding="utf-8"))
    return b0, b1


def comparison_rows(b0: dict, b1: dict, b2: dict) -> list[dict[str, Any]]:
    b2_outer = b2["outer_test"]
    return [
        {"benchmark": "B0 context-only", **b0["spatial_holdout"]["random_forest"], "coverage": b0["spatial_holdout"]["conformal"]["empirical_coverage"]},
        {"benchmark": "B1 environmental", **b1["spatial_holdout"]["random_forest"], "coverage": b1["spatial_holdout"]["conformal"]["empirical_coverage"]},
        {
            "benchmark": "B2 spatial robust",
            "n": b2_outer["n"],
            "mae": b2_outer["mae"],
            "rmse": b2_outer["rmse"],
            "r2": b2_outer["r2"],
            "median_absolute_error": b2_outer["median_absolute_error"],
            "soc_min": b2_outer["soc_min"],
            "soc_max": b2_outer["soc_max"],
            "coverage": b2_outer["conformal"]["empirical_coverage"],
        },
    ]


def create_comparison_figure(rows: list[dict[str, Any]]) -> None:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    labels = [r["benchmark"].split()[0] for r in rows]
    mae = [r["mae"] for r in rows]
    rmse = [r["rmse"] for r in rows]
    r2 = [r["r2"] for r in rows]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), dpi=240)
    colors = ["#64748b", "#2563eb", "#0f766e"]
    for ax, values, title, ylabel in [
        (axes[0], mae, "MAE", "g kg$^{-1}$"),
        (axes[1], rmse, "RMSE", "g kg$^{-1}$"),
        (axes[2], r2, "R$^2$", "score"),
    ]:
        ax.bar(labels, values, color=colors, width=0.62)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        for idx, value in enumerate(values):
            ax.text(idx, value, f"{value:.3f}", ha="center", va="bottom", fontsize=8)
    fig.suptitle("Real LUCAS agricultural benchmark: fixed spatial test n=1,694")
    fig.text(0.5, 0.01, "Independent retrospective benchmark; no same-sample soil chemistry; LUCAS agricultural observations.", ha="center", fontsize=8)
    plt.tight_layout(rect=(0, 0.04, 1, 0.94))
    plt.savefig(FIGURE_DIR / "b0-b1-b2-real-benchmark-comparison.png")
    plt.close()
