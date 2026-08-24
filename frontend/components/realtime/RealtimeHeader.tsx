"use client";

// MASTER PROMPT #45: every page's status area. Shows CONNECTION LOST +
// last valid update instead of ever rendering stale values as realtime.

import { useTicker } from "@/lib/useTicker";
import DataStatusBadge from "@/components/ui/DataStatusBadge";

export default function RealtimeHeader({ title, subtitle }: { title: string; subtitle?: string }) {
  const ticker = useTicker();

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-soft px-6 py-4">
      <div>
        <div className="text-[10.5px] uppercase tracking-wider text-text-faint">PSX · Commercial Banks</div>
        <h1 className="font-display text-xl font-semibold">{title}</h1>
        {subtitle && <p className="mt-0.5 text-[12.5px] text-text-dim">{subtitle}</p>}
      </div>
      <div className="flex items-center gap-3">
        {ticker.feedUnavailable ? (
          <div className="rounded border border-red/30 bg-red/10 px-3 py-1.5 text-[11.5px] text-red">
            CONNECTION LOST — last valid update: {ticker.lastUpdate ? new Date(ticker.lastUpdate).toLocaleTimeString() : "—"}
          </div>
        ) : (
          <DataStatusBadge status={(ticker.dataStatus as any) || "UNKNOWN"} />
        )}
        <span className="font-mono-data text-[11.5px] text-text-faint">
          Last Update: {ticker.lastUpdate ? new Date(ticker.lastUpdate).toLocaleTimeString() : "—"}
        </span>
      </div>
    </div>
  );
}
