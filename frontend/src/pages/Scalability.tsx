export function Scalability() {
  const sites = ["LL1 Spain / Portugal", "LL2 Austria", "LL3 Germany", "LL4 Romania", "LL5 Slovenia"];
  return (
    <main className="page">
      <section className="panel">
        <h2>Multi-Site Scalability</h2>
        <p className="muted">Deployment-ready architecture demonstration only: synthetic Living Lab-type regions feed comparable MRV outputs through one canonical schema and engine. These are not actual TRAILS4SOIL experimental farms.</p>
        <div className="kpi-grid compact">
          <div className="metric"><span>Living Lab-type regions</span><strong>5</strong></div>
          <div className="metric"><span>Synthetic monitored plots</span><strong>10</strong></div>
          <div className="metric"><span>Monthly observations</span><strong>320+</strong></div>
          <div className="metric"><span>Latest deterministic update</span><strong>2026-08</strong></div>
        </div>
        <div className="site-flow">
          <div className="site-nodes">{sites.map((s) => <span key={s}>{s}</span>)}</div>
          <div className="flow vertical"><span>Canonical Observation Schema</span><span>SoilTwin-MRV Core</span><span>Common MRV Schema</span><span>Comparable Indicators / Export</span></div>
        </div>
      </section>
      <section className="panel">
        <h2>Canonical Schema</h2>
        <pre>{`{
  "site_id": "LL1-IBERIA",
  "plot_id": "LL1-ES-01",
  "timestamp": "2026-08-01",
  "indicator": "Soil Organic Carbon",
  "value": 2.48,
  "unit": "%",
  "source_type": "model_estimate",
  "method": "AI multimodal estimation",
  "quality_flag": "model_estimate_with_uncertainty",
  "uncertainty": 0.18
}`}</pre>
      </section>
    </main>
  );
}
