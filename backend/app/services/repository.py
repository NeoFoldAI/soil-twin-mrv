from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from app.services.database import table_payloads

ROOT = Path(__file__).resolve().parents[3]
DEMO = ROOT / "data" / "demo"


@lru_cache
def plots_df() -> pd.DataFrame:
    return pd.DataFrame(table_payloads("plots"))


@lru_cache
def observations_df() -> pd.DataFrame:
    df = pd.DataFrame(table_payloads("observations"))
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    numeric_cols = [
        "soc_measured", "soc_reference", "soil_moisture", "ndvi", "precipitation_mm",
        "air_temperature_c", "soil_temperature_c", "red", "green", "blue", "nir", "swir",
        "last_observed_soc", "days_since_last_ground_observation", "months_since_baseline",
        "months_since_last_measurement", "cumulative_precipitation_since_last_sample",
        "intervention_active", "months_since_intervention",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


@lru_cache
def seed_mrv() -> list[dict[str, Any]]:
    return pd.read_json(DEMO / "mrv_seed.json").to_dict(orient="records")


def reset_cache() -> None:
    plots_df.cache_clear()
    observations_df.cache_clear()
    seed_mrv.cache_clear()
