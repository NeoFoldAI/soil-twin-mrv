import { Area, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Scatter, Tooltip, XAxis, YAxis } from "recharts";
import type { TimeSeriesRecord } from "../types/domain";

export function SocTimeline({ data }: { data: TimeSeriesRecord[] }) {
  const chartData = data.map((d) => ({
    date: d.timestamp.slice(0, 7),
    estimated: d.soc_estimated,
    measured: d.soc_measured,
    lower: d.soc_lower,
    upper: d.soc_upper,
    band: d.soc_upper && d.soc_lower ? d.soc_upper - d.soc_lower : 0,
    moisture: d.soil_moisture,
    ndvi: d.ndvi,
  }));
  return (
    <ResponsiveContainer width="100%" height={320}>
      <ComposedChart data={chartData} margin={{ top: 12, right: 22, left: 0, bottom: 0 }}>
        <CartesianGrid stroke="#e5e7eb" vertical={false} />
        <XAxis dataKey="date" minTickGap={32} />
        <YAxis width={84} domain={["dataMin - 0.2", "dataMax + 0.2"]} tickFormatter={(v) => `${Number(v).toFixed(2)}%`} />
        <Tooltip formatter={(value) => (typeof value === "number" ? value.toFixed(3) : value)} />
        <Legend />
        <Area dataKey="upper" name="Upper uncertainty bound" stroke="none" fill="#dbeafe" fillOpacity={0.55} />
        <Area dataKey="lower" name="Lower uncertainty bound" stroke="none" fill="#ffffff" fillOpacity={1} />
        <Line type="monotone" dataKey="estimated" name="AI estimated SOC" stroke="#2563eb" strokeWidth={2} dot={false} />
        <Scatter dataKey="measured" name="Observed lab SOC" fill="#111827" />
      </ComposedChart>
    </ResponsiveContainer>
  );
}
