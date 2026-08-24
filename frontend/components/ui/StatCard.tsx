import clsx from "clsx";
import type { ReactNode } from "react";

export default function StatCard({
  label,
  value,
  sub,
  accentClass,
}: {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  accentClass?: string;
}) {
  return (
    <div className="rounded-lg border border-border-soft bg-panel/80 p-4">
      <div className="text-[10.5px] uppercase tracking-wider text-text-faint">{label}</div>
      <div className={clsx("mt-1.5 font-mono-data text-xl font-semibold", accentClass || "text-text")}>{value}</div>
      {sub && <div className="mt-1 text-[11.5px] text-text-dim">{sub}</div>}
    </div>
  );
}
