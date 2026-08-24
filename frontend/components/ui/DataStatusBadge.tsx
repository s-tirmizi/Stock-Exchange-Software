import clsx from "clsx";
import type { DataStatus } from "@/lib/types";

// MASTER PROMPT #6: every market-data screen must clearly indicate
// LIVE / DELAYED / HISTORICAL / DEMO -- never "LIVE" just because JS is
// updating the screen. This is the single component that renders that
// label everywhere, so the rule is enforced in one place.

const STYLES: Record<string, string> = {
  LIVE: "bg-green/10 text-green border-green/30",
  DELAYED: "bg-amber/10 text-amber border-amber/30",
  HISTORICAL: "bg-purple/10 text-purple border-purple/30",
  DEMO: "bg-amber/15 text-amber border-amber/40",
  UNAVAILABLE: "bg-red/10 text-red border-red/30",
  UNKNOWN: "bg-panel-2 text-text-faint border-border-soft",
};

export default function DataStatusBadge({ status, className }: { status: DataStatus | string; className?: string }) {
  const s = status || "UNKNOWN";
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1.5 rounded px-2 py-0.5 text-[10.5px] font-mono-data font-semibold uppercase tracking-wider border",
        STYLES[s] || STYLES.UNKNOWN,
        className
      )}
    >
      <span className={clsx("status-dot", s === "LIVE" ? "bg-green shadow-[0_0_7px_#34d999]" : s === "DEMO" ? "bg-amber" : "bg-current")} />
      {s}
    </span>
  );
}
