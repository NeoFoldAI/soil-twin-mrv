import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { RecapImpact as Impact } from "../types/domain";
import { fmt } from "../utils/format";

export function RecapImpact({ impacts }: { impacts: Impact[] }) {
  return (
    <main className="page">
      <section className="panel">
        <h2>ReCAP Monitoring</h2>
        <p className="muted">This demonstrator monitors temporal change associated with management periods. It does not infer causal treatment effects.</p>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={impacts}>
            <CartesianGrid stroke="#e5e7eb" vertical={false} />
            <XAxis dataKey="plot_id" />
            <YAxis tickFormatter={(v) => `${v} pp`} />
            <Tooltip />
            <Bar dataKey="estimated_delta_soc_pp" name="Estimated delta SOC, percentage points" fill="#2f855a" />
          </BarChart>
        </ResponsiveContainer>
      </section>
      <div className="impact-grid">
        {impacts.map((i) => (
          <article className="impact-card" key={i.plot_id}>
            <span className="eyebrow">{i.region}</span>
            <h3>{i.plot_id} · {i.practice}</h3>
            <dl className="facts">
              <dt>Baseline SOC</dt><dd>{fmt.pct(i.baseline_soc)}</dd>
              <dt>Current estimated SOC</dt><dd>{fmt.pct(i.current_estimated_soc)}</dd>
              <dt>Estimated delta</dt><dd>{fmt.pp(i.estimated_delta_soc_pp)} +/- {fmt.pct(i.uncertainty)}</dd>
              <dt>Days since intervention</dt><dd>{i.days_since_intervention}</dd>
              <dt>Ground observations</dt><dd>{i.baseline_ground_observations} baseline / {i.post_intervention_ground_observations} post-intervention</dd>
              <dt>Data sufficiency</dt><dd>{i.data_sufficiency}</dd>
              <dt>Moisture / NDVI</dt><dd>{fmt.num(i.soil_moisture_current, 3)} / {fmt.num(i.ndvi_current, 3)}</dd>
            </dl>
            <small>{i.label}</small>
          </article>
        ))}
      </div>
    </main>
  );
}
