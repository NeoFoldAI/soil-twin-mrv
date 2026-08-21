import { Database, Satellite, Sprout } from "lucide-react";
import { SocTimeline } from "../components/SocTimeline";
import type { Plot, TimeSeriesRecord, TwinState } from "../types/domain";
import { fmt } from "../utils/format";

export function DigitalSoilTwin({ plot, twin, timeseries, provenance }: { plot?: Plot; twin?: TwinState; timeseries: TimeSeriesRecord[]; provenance?: Record<string, unknown> }) {
  const latest = timeseries.length ? timeseries[timeseries.length - 1] : undefined;
  return (
    <main className="page">
      <section className="twin-hero">
        <div>
          <span className="eyebrow">Digital Soil Twin</span>
          <h2>{plot?.plot_id} · {plot?.farm_name}</h2>
          <p>Measured SOC points are shown separately from AI estimated trajectory and uncertainty. This view is designed for traceable interpretation, not regulatory certification.</p>
          <div className="hero-facts">
            <span>{plot?.region}</span>
            <span>{plot?.crop_type}</span>
            <span>{plot?.soil_type}</span>
            <span>{plot?.area_ha} ha</span>
            <span>{plot?.management_practice}</span>
            {plot?.recap_practice && <span>ReCAP: {plot.recap_practice}</span>}
          </div>
          <p className="site-note">{plot?.site_notice}</p>
        </div>
        <div className="soc-reading">
          <span>SOC estimate</span>
          <strong>{fmt.pct(twin?.current_soc)}</strong>
          <small>95% conformal prediction interval: {fmt.pct(latest?.soc_lower)} to {fmt.pct(latest?.soc_upper)}</small>
        </div>
      </section>
      <div className="kpi-grid compact">
        <div className="metric"><Sprout size={18} /><span>Crop</span><strong>{plot?.crop_type}</strong></div>
        <div className="metric"><Database size={18} /><span>Latest ground sample</span><strong>{fmt.date(twin?.last_observation)}</strong></div>
        <div className="metric"><Satellite size={18} /><span>NDVI</span><strong>{fmt.num(twin?.ndvi, 3)}</strong></div>
        <div className="metric"><Sprout size={18} /><span>Soil moisture</span><strong>{fmt.num(twin?.soil_moisture, 3)}</strong></div>
        <div className="metric"><Database size={18} /><span>Calibration status</span><strong>{twin?.calibration_status}</strong></div>
        <div className="metric"><Database size={18} /><span>Data completeness</span><strong>{fmt.num((twin?.data_completeness ?? 0) * 100, 0)}%</strong></div>
      </div>
      <section className="panel">
        <h2>SOC Timeline: Observed vs AI Estimated</h2>
        <p className="muted">Legend: black points = ground measurement; blue line = model-supported SOC estimate; shaded area = calibrated conformal uncertainty interval; event labels mark management/intervention observations.</p>
        <SocTimeline data={timeseries} />
      </section>
      <section className="panel">
        <h2>Ground-Observation Anchoring</h2>
        <dl className="facts">
          <dt>Latest ground SOC anchor</dt><dd>{fmt.pct(latest?.last_observed_soc)}</dd>
          <dt>Current-month ground SOC</dt><dd>{fmt.pct(latest?.soc_measured)}</dd>
          <dt>Days since calibration</dt><dd>{twin?.days_since_last_ground_observation ?? "No ground observation"}</dd>
          <dt>Ground observations</dt><dd>{twin?.ground_observation_count}</dd>
          <dt>Model version</dt><dd>{twin?.model_version}</dd>
        </dl>
      </section>
      <section className="panel">
        <h2>Evidence Chain</h2>
        <div className="flow">
          {((provenance?.evidence_chain as string[]) ?? []).map((step) => <span key={step}>{step}</span>)}
        </div>
        <div className="provenance-row">
          {twin?.provenance.map((p) => <span className="tag" key={p}>{p}</span>)}
        </div>
      </section>
    </main>
  );
}
