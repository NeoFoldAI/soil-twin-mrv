from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DEMO = ROOT / "data" / "demo"
DB_PATH = Path(os.environ.get("SOILTWIN_DB_PATH", DEMO / "soil_twin.sqlite"))


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS plots (
              plot_id TEXT PRIMARY KEY,
              payload TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS observations (
              observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
              plot_id TEXT NOT NULL,
              timestamp TEXT NOT NULL,
              payload TEXT NOT NULL,
              created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS twin_states (
              state_id INTEGER PRIMARY KEY AUTOINCREMENT,
              plot_id TEXT NOT NULL,
              timestamp TEXT NOT NULL,
              current_soc REAL NOT NULL,
              lower_bound REAL NOT NULL,
              upper_bound REAL NOT NULL,
              soil_moisture REAL,
              ndvi REAL,
              last_ground_observation TEXT,
              days_since_ground_observation INTEGER,
              model_version TEXT,
              confidence TEXT,
              data_quality TEXT,
              payload TEXT NOT NULL,
              created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS mrv_records (
              record_id TEXT PRIMARY KEY,
              plot_id TEXT NOT NULL,
              timestamp TEXT NOT NULL,
              value REAL NOT NULL,
              uncertainty REAL,
              method TEXT,
              model_version TEXT,
              provenance TEXT,
              evidence TEXT,
              quality_flag TEXT,
              payload TEXT NOT NULL,
              created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        if conn.execute("SELECT COUNT(*) FROM plots").fetchone()[0] == 0:
            plots = pd.read_json(DEMO / "plots.json")
            for row in plots.to_dict(orient="records"):
                conn.execute("INSERT INTO plots(plot_id, payload) VALUES (?, ?)", (row["plot_id"], json.dumps(row, default=str)))
        if conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == 0:
            obs = pd.read_csv(DEMO / "observations.csv")
            for row in obs.to_dict(orient="records"):
                conn.execute(
                    "INSERT INTO observations(plot_id, timestamp, payload) VALUES (?, ?, ?)",
                    (row["plot_id"], row["timestamp"], json.dumps(_clean(row), default=str)),
                )
        conn.commit()


def _clean(row: dict[str, Any]) -> dict[str, Any]:
    clean = {}
    for key, value in row.items():
        if isinstance(value, (dict, list)):
            clean[key] = value
            continue
        if pd.isna(value):
            clean[key] = None
        else:
            clean[key] = value
    return clean


def table_payloads(table: str) -> list[dict[str, Any]]:
    init_db()
    with connect() as conn:
        rows = conn.execute(f"SELECT payload FROM {table}").fetchall()
    return [json.loads(r["payload"]) for r in rows]


def insert_observation(payload: dict[str, Any]) -> int:
    init_db()
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO observations(plot_id, timestamp, payload) VALUES (?, ?, ?)",
            (payload["plot_id"], str(payload["timestamp"]), json.dumps(_clean(payload), default=str)),
        )
        conn.commit()
        return int(cur.lastrowid)


def insert_twin_state(payload: dict[str, Any]) -> int:
    init_db()
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO twin_states(
              plot_id, timestamp, current_soc, lower_bound, upper_bound, soil_moisture, ndvi,
              last_ground_observation, days_since_ground_observation, model_version, confidence,
              data_quality, payload
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["plot_id"],
                str(payload["last_twin_update"]),
                payload["current_soc"],
                payload["soc_lower"],
                payload["soc_upper"],
                payload["soil_moisture"],
                payload["ndvi"],
                None if payload.get("last_observation") is None else str(payload.get("last_observation")),
                payload.get("days_since_last_ground_observation"),
                payload["model_version"],
                payload["confidence"],
                payload["data_quality"],
                json.dumps(_clean(payload), default=str),
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def insert_mrv_record(payload: dict[str, Any]) -> None:
    init_db()
    with connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO mrv_records(
              record_id, plot_id, timestamp, value, uncertainty, method, model_version,
              provenance, evidence, quality_flag, payload
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["record_id"],
                payload["plot_id"],
                str(payload["timestamp"]),
                payload["value"],
                payload["uncertainty"],
                payload["method"],
                payload["model_version"],
                payload["source"],
                json.dumps(payload["evidence"], default=str),
                payload["quality_flag"],
                json.dumps(_clean(payload), default=str),
            ),
        )
        conn.commit()
