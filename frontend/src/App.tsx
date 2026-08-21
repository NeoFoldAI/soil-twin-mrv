import { Activity, BarChart3, Database, GitBranch, Map, ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "./services/api";
import type { MRVRecord, ModelMetrics, NetworkSummary, Plot, RecapImpact, TimeSeriesRecord, TwinState } from "./types/domain";
import { NetworkOverview } from "./pages/NetworkOverview";
import { DigitalSoilTwin } from "./pages/DigitalSoilTwin";
import { MRVExplorer } from "./pages/MRVExplorer";
import { RecapImpact as RecapImpactPage } from "./pages/RecapImpact";
import { ModelQuality } from "./pages/ModelQuality";
import { Scalability } from "./pages/Scalability";

type Page = "overview" | "twin" | "mrv" | "recap" | "quality" | "scale";

const nav: { id: Page; label: string; icon: React.ElementType }[] = [
  { id: "overview", label: "Network", icon: Map },
  { id: "twin", label: "Digital Twin", icon: Activity },
  { id: "mrv", label: "MRV Explorer", icon: Database },
  { id: "recap", label: "ReCAP Monitoring", icon: BarChart3 },
  { id: "quality", label: "Model Quality", icon: ShieldCheck },
  { id: "scale", label: "Scalability", icon: GitBranch },
];

export default function App() {
  const [page, setPage] = useState<Page>("overview");
  const [plots, setPlots] = useState<Plot[]>([]);
  const [summary, setSummary] = useState<NetworkSummary>();
  const [selectedPlotId, setSelectedPlotId] = useState("LL1-ES-01");
  const [twin, setTwin] = useState<TwinState>();
  const [timeseries, setTimeseries] = useState<TimeSeriesRecord[]>([]);
  const [records, setRecords] = useState<MRVRecord[]>([]);
  const [metrics, setMetrics] = useState<ModelMetrics>();
  const [impacts, setImpacts] = useState<RecapImpact[]>([]);
  const [dataMode, setDataMode] = useState<{ active_mode: string; note: string }>();
  const [provenance, setProvenance] = useState<Record<string, unknown>>();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.plots(), api.summary(), api.mrv(), api.metrics(), api.recap(), api.dataMode()])
      .then(([p, s, m, model, recap, mode]) => {
        setPlots(p);
        setSummary(s);
        setRecords(m);
        setMetrics(model);
        setImpacts(recap);
        setDataMode(mode);
        if (p[0] && !p.some((plot) => plot.plot_id === selectedPlotId)) setSelectedPlotId(p[0].plot_id);
      })
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    Promise.all([api.twin(selectedPlotId), api.timeseries(selectedPlotId), api.provenance(selectedPlotId)])
      .then(([t, ts, prov]) => {
        setTwin(t);
        setTimeseries(ts);
        setProvenance(prov);
      })
      .catch((e) => setError(e.message));
  }, [selectedPlotId]);

  const selectedPlot = plots.find((p) => p.plot_id === selectedPlotId);

  return (
    <div className="app">
      <header className="topbar">
        <div>
          <span className="eyebrow">Neofold AI Ltd. technology concept</span>
          <h1>SoilTwin-MRV</h1>
          <p>AI-driven multimodal Digital Soil Twin for scalable SOC Monitoring, Reporting and Verification.</p>
          {dataMode && <span className="mode-badge">{dataMode.active_mode}: {dataMode.note}</span>}
        </div>
        <select value={selectedPlotId} onChange={(e) => setSelectedPlotId(e.target.value)} aria-label="Selected plot">
          {plots.map((plot) => <option value={plot.plot_id} key={plot.plot_id}>{plot.plot_id} · {plot.crop_type}</option>)}
        </select>
      </header>
      <nav className="nav">
        {nav.map(({ id, label, icon: Icon }) => (
          <button key={id} className={page === id ? "active" : ""} onClick={() => setPage(id)}>
            <Icon size={17} />
            {label}
          </button>
        ))}
      </nav>
      {error && <div className="error">API connection issue: {error}. Start the FastAPI backend on port 8000.</div>}
      {summary && page === "overview" && <NetworkOverview plots={plots} summary={summary} selectedPlotId={selectedPlotId} selectedTwin={twin} onSelectPlot={setSelectedPlotId} />}
      {page === "twin" && <DigitalSoilTwin plot={selectedPlot} twin={twin} timeseries={timeseries} provenance={provenance} />}
      {page === "mrv" && <MRVExplorer records={records} plots={plots} />}
      {page === "recap" && <RecapImpactPage impacts={impacts} />}
      {page === "quality" && <ModelQuality metrics={metrics} />}
      {page === "scale" && <Scalability />}
    </div>
  );
}
