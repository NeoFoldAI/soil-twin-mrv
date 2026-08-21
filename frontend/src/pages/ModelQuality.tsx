import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { KpiCard } from "../components/KpiCard";
import type { ModelMetrics } from "../types/domain";

export function ModelQuality({ metrics }: { metrics?: ModelMetrics }) {
  return (
    <main className="page">
      <div className="kpi-grid compact">
        <KpiCard label="Model version" value={metrics?.model_version ?? "Loading"} detail="Baseline Random Forest" />
        <KpiCard label="MAE" value={metrics?.mae ?? "Loading"} detail="Demonstrator validation metric" />
        <KpiCard label="RMSE" value={metrics?.rmse ?? "Loading"} detail="Chronological hold-out" />
        <KpiCard label="R²" value={metrics?.r2 ?? "Loading"} detail="Not validated field performance" />
        <KpiCard label="Conformal coverage" value={metrics ? `${(metrics.empirical_coverage * 100).toFixed(0)}%` : "Loading"} detail={`${((metrics?.nominal_coverage ?? 0) * 100).toFixed(0)}% nominal`} />
        <KpiCard label="Mean interval width" value={metrics?.mean_interval_width ?? "Loading"} detail="SOC percentage points" />
      </div>
      <section className="panel">
        <h2>Trustworthy AI and Data Quality</h2>
        <p className="muted">{metrics?.validation_note}</p>
        <p><strong>Training period:</strong> {metrics?.training_period}</p>
        <p><strong>Features:</strong> {metrics?.features.join(", ")}</p>
        <p><strong>Uncertainty method:</strong> {metrics?.uncertainty_method}; empirical coverage is calculated on demonstration hold-out data.</p>
      </section>
      <section className="panel">
        <h2>Temporal vs Cross-Plot Validation</h2>
        <div className="kpi-grid compact">
          <KpiCard label="Temporal MAE" value={metrics?.temporal_holdout.mae ?? "Loading"} detail="Known plots over time" />
          <KpiCard label="Temporal RMSE" value={metrics?.temporal_holdout.rmse ?? "Loading"} detail="Chronological hold-out" />
          <KpiCard label="Cross-plot MAE" value={metrics?.cross_plot_generalisation.mae ?? "Loading"} detail="Unseen plot groups" />
          <KpiCard label="Cross-plot RMSE" value={metrics?.cross_plot_generalisation.rmse ?? "Loading"} detail="Harder transfer test" />
        </div>
      </section>
      <section className="panel">
        <h2>Feature Importance</h2>
        <ResponsiveContainer width="100%" height={320}>
          <BarChart data={metrics?.feature_importance ?? []} layout="vertical" margin={{ left: 120 }}>
            <CartesianGrid stroke="#e5e7eb" horizontal={false} />
            <XAxis type="number" />
            <YAxis type="category" dataKey="feature" width={160} />
            <Tooltip />
            <Bar dataKey="importance" fill="#2563eb" />
          </BarChart>
        </ResponsiveContainer>
      </section>
    </main>
  );
}
