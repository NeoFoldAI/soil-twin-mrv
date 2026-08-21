from __future__ import annotations

from pathlib import Path

import pandas as pd
import shapefile

from .config import DATA_DIR


class LucasDataMissing(FileNotFoundError):
    pass


def candidate_raw_files(data_dir: Path = DATA_DIR) -> list[Path]:
    if not data_dir.exists():
        return []
    suffixes = {".csv", ".tsv", ".xlsx", ".xls", ".parquet", ".shp"}
    return [p for p in data_dir.rglob("*") if p.is_file() and p.suffix.lower() in suffixes and not p.name.startswith("~")]


def read_shapefile(path: Path) -> pd.DataFrame:
    reader = shapefile.Reader(str(path))
    field_names = [field[0] for field in reader.fields[1:]]
    rows = []
    for record, shape in zip(reader.records(), reader.shapes(), strict=True):
        row = dict(zip(field_names, record, strict=True))
        if shape.points:
            lon, lat = shape.points[0]
            row["_lon"] = lon
            row["_lat"] = lat
        rows.append(row)
    return pd.DataFrame(rows)


def read_table(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, low_memory=False)
    if suffix == ".tsv":
        return pd.read_csv(path, sep="\t", low_memory=False)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    if suffix == ".shp":
        return read_shapefile(path)
    raise ValueError(f"Unsupported file type: {path}")


def find_primary_lucas_table(data_dir: Path = DATA_DIR) -> tuple[Path, pd.DataFrame]:
    files = candidate_raw_files(data_dir)
    if not files:
        raise LucasDataMissing(
            f"No LUCAS raw tables found in {data_dir}. Place authorised LUCAS 2015 TOPSOIL files here; raw files are ignored by git."
        )
    best: tuple[int, Path, pd.DataFrame] | None = None
    for path in files:
        try:
            df = read_table(path)
        except Exception:
            continue
        columns = {str(c).strip() for c in df.columns}
        score = 0
        for token in ["OC", "NUTS_0", "LC", "LU", "GPS", "TH_LAT", "TH_LONG", "_lat", "_lon"]:
            if any(token.lower() in c.lower() for c in columns):
                score += 1
        if best is None or score > best[0]:
            best = (score, path, df)
    if best is None or best[0] == 0:
        raise LucasDataMissing(f"Found files in {data_dir}, but none looked like a LUCAS 2015 TOPSOIL table.")
    return best[1], best[2]
