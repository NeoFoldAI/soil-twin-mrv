from __future__ import annotations

import re

import numpy as np
import pandas as pd

from .config import (
    AGRICULTURAL_KEYWORDS,
    COUNTRY_CANDIDATES,
    DIAGNOSTIC_ONLY,
    LAND_COVER_CANDIDATES,
    LAND_USE_CANDIDATES,
    LAT_CANDIDATES,
    LON_CANDIDATES,
    REJECT_EXACT,
    REJECT_SUBSTRINGS,
    SELECTED_COUNTRIES,
    SOC_CANDIDATES,
)


def find_column(df: pd.DataFrame, candidates: list[str], required: bool = True) -> str | None:
    lookup = {str(c).strip().lower(): c for c in df.columns}
    for candidate in candidates:
        if candidate.lower() in lookup:
            return str(lookup[candidate.lower()])
    for col in df.columns:
        normalized = re.sub(r"[^a-z0-9]", "", str(col).lower())
        for candidate in candidates:
            if re.sub(r"[^a-z0-9]", "", candidate.lower()) == normalized:
                return str(col)
    if required:
        raise KeyError(f"Could not find any required column from {candidates}")
    return None


def normalise_lucas(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, str]]:
    soc = find_column(df, SOC_CANDIDATES)
    country = find_column(df, COUNTRY_CANDIDATES)
    lat = find_column(df, LAT_CANDIDATES)
    lon = find_column(df, LON_CANDIDATES)
    lc = find_column(df, LAND_COVER_CANDIDATES, required=False)
    lu = find_column(df, LAND_USE_CANDIDATES, required=False)
    out = df.copy()
    out["_soc"] = pd.to_numeric(out[soc], errors="coerce")
    out["_country"] = out[country].astype(str).str.upper().str.strip()
    out["_lat"] = pd.to_numeric(out[lat], errors="coerce")
    out["_lon"] = pd.to_numeric(out[lon], errors="coerce")
    out["_land_cover"] = out[lc].astype(str) if lc else ""
    out["_land_use"] = out[lu].astype(str) if lu else ""
    return out, {"soc": soc, "country": country, "lat": lat, "lon": lon, "land_cover": lc or "", "land_use": lu or ""}


def trails_country_subset(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["_country"].isin(SELECTED_COUNTRIES)].copy()


def agricultural_subset(df: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    text = (df["_land_cover"].fillna("") + " " + df["_land_use"].fillna("")).str.lower()
    if text.str.strip().eq("").all():
        return df.iloc[0:0].copy(), "No land-cover/use description columns available; agricultural subset not derived from unknown category codes."
    pattern = "|".join(re.escape(k) for k in AGRICULTURAL_KEYWORDS)
    mask = text.str.contains(pattern, regex=True, na=False)
    return df[mask].copy(), f"Included records whose land-cover/use descriptions contain: {', '.join(AGRICULTURAL_KEYWORDS)}."


def classify_feature(column: str) -> tuple[str, str]:
    if column.startswith("_"):
        return "rejected", "Internal derived target/helper column."
    if column in DIAGNOSTIC_ONLY:
        return "diagnostic-only", "Same-sample laboratory/soil property; useful only for secondary diagnostics."
    if column in REJECT_EXACT:
        return "rejected", "Identifier, target, SOC-derived, or same-sample laboratory shortcut."
    lowered = column.lower()
    if any(token in lowered for token in REJECT_SUBSTRINGS):
        return "rejected", "Potential target leakage or same-sample soil chemistry/texture shortcut."
    if lowered in {"lc", "lu", "nuts_0", "nuts_1", "nuts_2", "nuts_3"} or "desc" in lowered:
        return "accepted", "Contextual geography/land-cover covariate available to an MRV system."
    if np.issubdtype(pd.Series([], dtype="float64").dtype, np.number):
        pass
    return "accepted", "Candidate contextual/ancillary covariate; screened against explicit leakage rules."


def leakage_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in df.columns:
        status, reason = classify_feature(str(col))
        rows.append({"feature": str(col), "status": status, "reason": reason})
    return pd.DataFrame(rows)


def accepted_features(df: pd.DataFrame) -> list[str]:
    leak = leakage_table(df)
    accepted = leak[leak["status"].eq("accepted")]["feature"].tolist()
    features = []
    for col in accepted:
        if col in df.columns and df[col].nunique(dropna=True) > 1:
            features.append(col)
    for internal in ["_lat", "_lon", "_country", "_land_cover", "_land_use"]:
        if internal in df.columns and df[internal].nunique(dropna=True) > 1:
            features.append(internal)
    return list(dict.fromkeys(features))


def add_spatial_blocks(df: pd.DataFrame, resolution: float = 1.0) -> pd.DataFrame:
    out = df.copy()
    out["_spatial_block"] = (
        np.floor(out["_lat"] / resolution).astype("Int64").astype(str)
        + "_"
        + np.floor(out["_lon"] / resolution).astype("Int64").astype(str)
    )
    return out
