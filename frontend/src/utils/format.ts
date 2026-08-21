export const fmt = {
  pct: (v?: number | null) => (v === null || v === undefined ? "Missing" : `${v.toFixed(2)}%`),
  pp: (v?: number | null) => (v === null || v === undefined ? "Missing" : `${v > 0 ? "+" : ""}${v.toFixed(2)} pp`),
  num: (v?: number | null, d = 1) => (v === null || v === undefined ? "Missing" : v.toFixed(d)),
  date: (v?: string | null) => (v ? new Date(v).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" }) : "No ground sample"),
};
