export interface Plot {
  plot_id: string;
  site_id: string;
  region: string;
  farm_name: string;
  latitude: number;
  longitude: number;
  geometry: GeoJSON.Polygon;
  crop_type: string;
  area_ha: number;
  soil_type: string;
  management_practice: string;
  recap_practice?: string | null;
  intervention_date?: string | null;
  living_lab_group?: string | null;
  site_notice?: string | null;
}

export interface TimeSeriesRecord {
  plot_id: string;
  timestamp: string;
  soc_measured?: number | null;
  soc_estimated?: number | null;
  soc_lower?: number | null;
  soc_upper?: number | null;
  soil_moisture?: number | null;
  ndvi?: number | null;
  precipitation_mm?: number | null;
  air_temperature_c?: number | null;
  management_event?: string | null;
  source_type: string;
  data_mode?: string | null;
  last_observed_soc?: number | null;
  days_since_last_ground_observation?: number | null;
  months_since_last_measurement?: number | null;
  cumulative_precipitation_since_last_sample?: number | null;
  measurement_quality_flag: string;
}

export interface TwinState {
  plot_id: string;
  current_soc: number;
  soc_uncertainty: number;
  soc_lower: number;
  soc_upper: number;
  soil_moisture: number;
  ndvi: number;
  management_state: string;
  last_observation?: string | null;
  days_since_last_ground_observation?: number | null;
  ground_observation_count: number;
  data_completeness: number;
  calibration_status: string;
  evidence_quality: Record<string, unknown>;
  last_twin_update: string;
  data_quality: string;
  confidence: string;
  provenance: string[];
  model_version: string;
}

export interface MRVRecord {
  record_id: string;
  plot_id: string;
  timestamp: string;
  indicator: string;
  value: number;
  unit: string;
  method: string;
  source: string;
  model_version: string;
  uncertainty: number;
  quality_flag: string;
  confidence: string;
  evidence: Record<string, unknown>;
}

export interface NetworkSummary {
  monitored_plots: number;
  total_area_ha: number;
  plots_with_recent_ground_measurements: number;
  mean_soc: number;
  estimated_soc_change_pp: number;
  active_recap_interventions: number;
  dataset_notice: string;
}

export interface ModelMetrics {
  model_version: string;
  mae: number;
  rmse: number;
  r2: number;
  training_period: string;
  validation_note: string;
  uncertainty_method: string;
  nominal_coverage: number;
  empirical_coverage: number;
  mean_interval_width: number;
  conformal_radius: number;
  temporal_holdout: Record<string, number>;
  cross_plot_generalisation: Record<string, number>;
  features: string[];
  feature_importance: { feature: string; importance: number }[];
}

export interface RecapImpact {
  plot_id: string;
  region: string;
  practice: string;
  baseline_soc: number;
  current_estimated_soc: number;
  estimated_delta_soc_pp: number;
  uncertainty: number;
  days_since_intervention: number;
  label: string;
  baseline_ground_observations: number;
  post_intervention_ground_observations: number;
  total_observations: number;
  data_sufficiency: string;
  ndvi_current: number;
  soil_moisture_current: number;
  management_events: string[];
}
