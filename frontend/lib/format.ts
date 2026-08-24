export function fmtPrice(v: number | null | undefined): string {
  if (v === null || v === undefined) return "—";
  return `Rs ${v.toFixed(2)}`;
}

export function fmtPct(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined) return "—";
  const sign = v > 0 ? "+" : "";
  return `${sign}${v.toFixed(digits)}%`;
}

export function fmtRatioPct(v: number | null | undefined, digits = 1): string {
  if (v === null || v === undefined) return "Data unavailable";
  return `${(v * 100).toFixed(digits)}%`;
}

export function fmtNumber(v: number | null | undefined): string {
  if (v === null || v === undefined) return "—";
  if (Math.abs(v) >= 1_000_000_000) return `${(v / 1_000_000_000).toFixed(2)}B`;
  if (Math.abs(v) >= 1_000_000) return `${(v / 1_000_000).toFixed(2)}M`;
  if (Math.abs(v) >= 1_000) return `${(v / 1_000).toFixed(1)}K`;
  return v.toLocaleString();
}

export function fmtOrNA(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined) return "Data unavailable";
  return v.toFixed(digits);
}

export function changeColorClass(v: number | null | undefined): string {
  if (v === null || v === undefined) return "text-text-dim";
  if (v > 0) return "text-green";
  if (v < 0) return "text-red";
  return "text-text-dim";
}
