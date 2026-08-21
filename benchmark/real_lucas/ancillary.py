from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import (
    ANCILLARY_REJECTED_COLUMNS,
    B1_ENVIRONMENTAL_FEATURES,
    BIOCLIM_FEATURES,
    DATA_DIR,
)


class LucasAncillaryMissing(FileNotFoundError):
    pass


def find_ancillary_file(data_dir: Path = DATA_DIR) -> Path:
    candidates = sorted(data_dir.rglob("*AncillaryData*.csv"))
    if not candidates:
        raise LucasAncillaryMissing(
            f"No LUCAS 2015 ancillary environmental CSV found in {data_dir}. "
            "Place the authorised LUCAS2015_AncillaryData_20201007.csv file there; raw files are ignored by git."
        )
    return candidates[0]


def read_ancillary(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    required = {"POI", "CLIMA_Cod", "Elevation", "Slope", "Aspect", "BioGeo", "Soil_Group", "Soil_Code", *BIOCLIM_FEATURES}
    missing = sorted(required.difference(df.columns))
    if missing:
        raise ValueError(f"Ancillary table is missing required official columns: {missing}")
    return df


def prepare_ancillary(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["Point_ID"] = pd.to_numeric(out["POI"], errors="coerce").astype("Int64")
    out["Elevation_ancillary"] = pd.to_numeric(out["Elevation"], errors="coerce")
    aspect_rad = np.deg2rad(pd.to_numeric(out["Aspect"], errors="coerce"))
    out["Aspect_sin"] = np.sin(aspect_rad)
    out["Aspect_cos"] = np.cos(aspect_rad)
    out["Natura2000_present"] = (
        out[["Natura2000_sitecode1", "Natura2000_sitecode2"]]
        .notna()
        .any(axis=1)
        .map({True: "yes", False: "no"})
    )
    for col in ["Slope", *BIOCLIM_FEATURES]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    keep = ["Point_ID", *B1_ENVIRONMENTAL_FEATURES]
    return out[keep]


def merge_ancillary(primary: pd.DataFrame, ancillary: pd.DataFrame) -> pd.DataFrame:
    if "Point_ID" not in primary.columns:
        raise KeyError("Primary LUCAS table must contain Point_ID for official ancillary merge.")
    left = primary.copy()
    left["Point_ID"] = pd.to_numeric(left["Point_ID"], errors="coerce").astype("Int64")
    merged = left.merge(ancillary, on="Point_ID", how="left", validate="many_to_one")
    return merged


def ancillary_audit(raw_ancillary: pd.DataFrame, prepared: pd.DataFrame, merged: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in raw_ancillary.columns:
        if col in ANCILLARY_REJECTED_COLUMNS:
            rows.append({"feature": col, "status": "rejected", "reason": ANCILLARY_REJECTED_COLUMNS[col]})
        elif col == "Elevation":
            rows.append({"feature": col, "status": "accepted-as-Elevation_ancillary", "reason": "Deployment-available topographic covariate."})
        elif col == "Aspect":
            rows.append({"feature": col, "status": "accepted-as-sin-cos", "reason": "Deployment-available terrain orientation encoded cyclically."})
        elif col in B1_ENVIRONMENTAL_FEATURES:
            rows.append({"feature": col, "status": "accepted", "reason": "Official ancillary environmental/contextual covariate available before SOC sampling."})
        else:
            rows.append({"feature": col, "status": "not-used", "reason": "Not part of the pre-registered B1 environmental feature manifest."})
    rows.append({
        "feature": "Natura2000_present",
        "status": "accepted-derived",
        "reason": "Binary protected-area-code availability flag derived without using high-cardinality site identifiers.",
    })
    rows.append({
        "feature": "_merge_coverage",
        "status": "diagnostic",
        "reason": f"{int(merged[B1_ENVIRONMENTAL_FEATURES].notna().any(axis=1).sum())} of {len(merged)} primary records have at least one ancillary value.",
    })
    return pd.DataFrame(rows)
