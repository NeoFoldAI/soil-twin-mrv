interface Props {
  label: string;
  value: string | number;
  detail?: string;
}

export function KpiCard({ label, value, detail }: Props) {
  return (
    <div className="kpi-card">
      <span>{label}</span>
      <strong>{value}</strong>
      {detail && <small>{detail}</small>}
    </div>
  );
}
