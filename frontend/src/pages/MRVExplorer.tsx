import { useMemo, useState } from "react";
import type { MRVRecord, Plot } from "../types/domain";
import { fmt } from "../utils/format";

export function MRVExplorer({ records, plots }: { records: MRVRecord[]; plots: Plot[] }) {
  const [filter, setFilter] = useState("all");
  const plotById = Object.fromEntries(plots.map((p) => [p.plot_id, p]));
  const visible = useMemo(() => records.filter((r) => filter === "all" || r.plot_id === filter).slice(-80).reverse(), [records, filter]);
  const representative = visible[0];
  return (
    <main className="page">
      <section className="toolbar">
        <h2>MRV Explorer</h2>
        <div className="toolbar-actions">
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="all">All plots</option>
            {plots.map((p) => <option value={p.plot_id} key={p.plot_id}>{p.plot_id} · {p.region}</option>)}
          </select>
          <a className="export-button" href={`http://127.0.0.1:8001/${filter === "all" ? "mrv/export" : `plots/${filter}/mrv/export`}?format=csv`}>Export MRV Package</a>
        </div>
      </section>
      {representative && (
        <section className="panel evidence-panel">
          <h2>Representative MRV Evidence Chain</h2>
          <div className="evidence-summary">
            <span><strong>Record</strong>{representative.record_id}</span>
            <span><strong>Plot / Site</strong>{representative.plot_id} · {plotById[representative.plot_id]?.site_id}</span>
            <span><strong>Timestamp</strong>{representative.timestamp}</span>
            <span><strong>Value</strong>{fmt.pct(representative.value)} +/- {fmt.pct(representative.uncertainty)}</span>
            <span><strong>Model</strong>{representative.model_version}</span>
            <span><strong>Calibration</strong>{String(representative.evidence.last_calibration_timestamp ?? "No ground sample")} · {String(representative.evidence.calibration_status ?? "Unknown")}</span>
          </div>
          <div className="flow">
            <span>Input Data</span><span>Harmonisation</span><span>Feature Engineering</span><span>SOC Model</span><span>Conformal Calibration</span><span>Digital Twin</span><span>MRV Export</span>
          </div>
        </section>
      )}
      <section className="table-panel">
        <table>
          <thead>
            <tr><th>Date</th><th>Plot</th><th>Region</th><th>Indicator</th><th>Value</th><th>Method</th><th>Model</th><th>Quality</th><th>Calibration</th><th>Provenance</th></tr>
          </thead>
          <tbody>
            {visible.map((r) => (
              <tr key={r.record_id}>
                <td>{r.timestamp}</td>
                <td>{r.plot_id}</td>
                <td>{plotById[r.plot_id]?.region}</td>
                <td>{r.indicator}</td>
                <td>{fmt.pct(r.value)} +/- {fmt.pct(r.uncertainty)}</td>
                <td>{r.method}</td>
                <td>{r.model_version}</td>
                <td><span className="pill">{r.quality_flag}</span></td>
                <td>{String(r.evidence.calibration_status ?? "Unknown")}</td>
                <td>{r.source}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Provenance Chain</h2>
        <div className="flow"><span>Source</span><span>Processing</span><span>{records[0]?.model_version}</span><span>MRV output with uncertainty</span></div>
      </section>
    </main>
  );
}
