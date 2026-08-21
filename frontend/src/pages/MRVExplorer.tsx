import { useMemo, useState } from "react";
import type { MRVRecord, Plot } from "../types/domain";
import { fmt } from "../utils/format";

export function MRVExplorer({ records, plots }: { records: MRVRecord[]; plots: Plot[] }) {
  const [filter, setFilter] = useState("all");
  const plotById = Object.fromEntries(plots.map((p) => [p.plot_id, p]));
  const visible = useMemo(() => records.filter((r) => filter === "all" || r.plot_id === filter).slice(-80).reverse(), [records, filter]);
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
      <section className="table-panel">
        <table>
          <thead>
            <tr><th>Date</th><th>Plot</th><th>Region</th><th>Indicator</th><th>Value</th><th>Method</th><th>Confidence</th><th>Calibration</th><th>Provenance</th></tr>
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
                <td><span className="pill">{r.confidence}</span></td>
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
