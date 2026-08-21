import { KpiCard } from "../components/KpiCard";
import { Notice } from "../components/Notice";
import { PlotMap } from "../components/PlotMap";
import type { NetworkSummary, Plot, TwinState } from "../types/domain";
import { fmt } from "../utils/format";

interface Props {
  plots: Plot[];
  summary: NetworkSummary;
  selectedPlotId: string;
  selectedTwin?: TwinState;
  onSelectPlot: (plotId: string) => void;
}

export function NetworkOverview({ plots, summary, selectedPlotId, selectedTwin, onSelectPlot }: Props) {
  const plot = plots.find((p) => p.plot_id === selectedPlotId);
  return (
    <main className="page">
      <Notice text={summary.dataset_notice} />
      <div className="kpi-grid">
        <KpiCard label="Monitored plots" value={summary.monitored_plots} detail="5 synthetic LL-type regions" />
        <KpiCard label="Total area" value={`${summary.total_area_ha} ha`} detail="Synthetic plot network" />
        <KpiCard label="Recent ground support" value={summary.plots_with_recent_ground_measurements} detail="Latest MRV records" />
        <KpiCard label="Mean SOC" value={fmt.pct(summary.mean_soc)} detail="Observed or estimated" />
        <KpiCard label="Mean ReCAP delta" value={fmt.pp(summary.estimated_soc_change_pp)} detail="Not causal attribution" />
        <KpiCard label="Active interventions" value={summary.active_recap_interventions} detail="ReCAP practice demos" />
      </div>
      <section className="two-column">
        <PlotMap plots={plots} selectedPlotId={selectedPlotId} onSelect={onSelectPlot} />
        <aside className="panel">
          <h2>{plot?.plot_id} Digital Twin Snapshot</h2>
          <dl className="facts">
            <dt>Region</dt><dd>{plot?.region}</dd>
            <dt>Farm</dt><dd>{plot?.farm_name}</dd>
            <dt>Site notice</dt><dd>{plot?.site_notice}</dd>
            <dt>Crop and soil</dt><dd>{plot?.crop_type} on {plot?.soil_type}</dd>
            <dt>Management</dt><dd>{plot?.management_practice}</dd>
            <dt>Current SOC</dt><dd>{fmt.pct(selectedTwin?.current_soc)} with +/- {fmt.pct(selectedTwin?.soc_uncertainty)}</dd>
            <dt>Calibration</dt><dd>{selectedTwin?.calibration_status} · {fmt.num((selectedTwin?.data_completeness ?? 0) * 100, 0)}% completeness</dd>
            <dt>Confidence</dt><dd><span className="pill">{selectedTwin?.confidence}</span></dd>
            <dt>Provenance</dt><dd>{selectedTwin?.provenance.join(", ")}</dd>
          </dl>
        </aside>
      </section>
    </main>
  );
}
