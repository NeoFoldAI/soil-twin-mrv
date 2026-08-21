import type { MRVRecord, ModelMetrics, NetworkSummary, Plot, RecapImpact, TimeSeriesRecord, TwinState } from "../types/domain";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://127.0.0.1:8001";

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`API error ${res.status} for ${path}`);
  return res.json();
}

export const api = {
  plots: () => get<Plot[]>("/plots"),
  summary: () => get<NetworkSummary>("/network/summary"),
  twin: (plotId: string) => get<TwinState>(`/plots/${plotId}/twin`),
  timeseries: (plotId: string) => get<TimeSeriesRecord[]>(`/plots/${plotId}/timeseries`),
  mrv: () => get<MRVRecord[]>("/mrv"),
  metrics: () => get<ModelMetrics>("/model/metrics"),
  recap: () => get<RecapImpact[]>("/recap/impact"),
  dataMode: () => get<{ active_mode: string; available_modes: string[]; note: string }>("/data-mode"),
  provenance: (plotId: string) => get<Record<string, unknown>>(`/plots/${plotId}/provenance`),
};
