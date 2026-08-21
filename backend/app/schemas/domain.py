from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


SourceType = Literal[
    "ground_observation",
    "satellite_derived",
    "weather",
    "farm_management",
    "model_estimate",
    "synthetic_demo",
]


class Plot(BaseModel):
    plot_id: str
    site_id: str
    region: str
    farm_name: str
    latitude: float
    longitude: float
    geometry: dict[str, Any]
    crop_type: str
    area_ha: float
    soil_type: str
    management_practice: str
    recap_practice: str | None = None
    intervention_date: date | None = None
    living_lab_group: str | None = None
    site_notice: str | None = None


class TimeSeriesRecord(BaseModel):
    plot_id: str
    timestamp: date
    soc_measured: float | None = None
    soc_estimated: float | None = None
    soc_lower: float | None = None
    soc_upper: float | None = None
    soil_moisture: float | None = None
    ndvi: float | None = None
    precipitation_mm: float | None = None
    air_temperature_c: float | None = None
    soil_temperature_c: float | None = None
    last_observed_soc: float | None = None
    days_since_last_ground_observation: int | None = None
    months_since_baseline: int | None = None
    months_since_last_measurement: int | None = None
    cumulative_precipitation_since_last_sample: float | None = None
    intervention_active: int | None = None
    months_since_intervention: int | None = None
    management_event: str | None = None
    source_type: SourceType
    data_mode: str | None = "DEMO"
    measurement_quality_flag: str


class TwinState(BaseModel):
    plot_id: str
    current_soc: float
    soc_uncertainty: float
    soc_lower: float
    soc_upper: float
    soil_moisture: float
    ndvi: float
    management_state: str
    last_observation: date | None
    days_since_last_ground_observation: int | None = None
    ground_observation_count: int
    data_completeness: float
    calibration_status: str
    evidence_quality: dict[str, Any]
    last_twin_update: datetime
    data_quality: str
    confidence: str
    provenance: list[SourceType]
    model_version: str


class MRVRecord(BaseModel):
    record_id: str
    plot_id: str
    timestamp: date
    indicator: str = "Soil Organic Carbon"
    value: float
    unit: str = "%"
    method: str
    source: str
    model_version: str
    uncertainty: float
    quality_flag: str
    confidence: str
    evidence: dict[str, Any]


class ModelMetrics(BaseModel):
    model_version: str
    mae: float
    rmse: float
    r2: float
    training_period: str
    validation_note: str
    uncertainty_method: str
    nominal_coverage: float
    empirical_coverage: float
    mean_interval_width: float
    conformal_radius: float
    temporal_holdout: dict[str, float]
    cross_plot_generalisation: dict[str, float]
    features: list[str]
    feature_importance: list[dict[str, float | str]]


class NetworkSummary(BaseModel):
    monitored_plots: int
    total_area_ha: float
    plots_with_recent_ground_measurements: int
    mean_soc: float
    estimated_soc_change_pp: float
    active_recap_interventions: int
    dataset_notice: str


class TwinUpdateRequest(BaseModel):
    timestamp: date
    soc_measured: float | None = Field(default=None, ge=0, le=10)
    soil_moisture: float | None = Field(default=None, ge=0, le=1)
    ndvi: float | None = Field(default=None, ge=0, le=1)
    precipitation_mm: float | None = Field(default=None, ge=0)
    air_temperature_c: float | None = None
    management_event: str | None = None
    source_type: SourceType = "ground_observation"
    data_mode: str = "DEMO"
    measurement_quality_flag: str = "new_observation"


class CanonicalObservation(BaseModel):
    site_id: str
    plot_id: str
    timestamp: date
    indicator: str
    value: float
    unit: str
    source_type: SourceType
    method: str
    quality_flag: str
    uncertainty: float | None = None
