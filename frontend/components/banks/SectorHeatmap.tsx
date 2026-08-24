"use client";

// MASTER PROMPT #14: Commercial Banks heatmap. Cell size can reflect
// market cap; color reflects daily return. Click -> canonical /bank/[symbol].

import { useState } from "react";
import Link from "next/link";
import clsx from "clsx";
import type { RankingRow } from "@/lib/types";
import { fmtNumber, fmtPct, fmtPrice } from "@/lib/format";

function heatColor(pct: number | null): string {
  if (pct === null) return "bg-panel-2";
  if (pct > 1.5) return "bg-green/40";
  if (pct > 0.3) return "bg-green/20";
  if (pct > -0.3) return "bg-panel-3";
  if (pct > -1.5) return "bg-red/20";
  return "bg-red/40";
}

export default function SectorHeatmap({ rows }: { rows: RankingRow[] }) {
  const [hovered, setHovered] = useState<string | null>(null);
  const maxCap = Math.max(...rows.map((r) => r.market_cap || 0), 1);

  return (
    <div className="grid grid-cols-2 gap-2 p-4 sm:grid-cols-4">
      {rows.map((r) => {
        const scale = 0.85 + 0.3 * ((r.market_cap || 0) / maxCap);
        return (
          <Link
            key={r.symbol}
            href={`/bank/${r.symbol}`}
            onMouseEnter={() => setHovered(r.symbol)}
            onMouseLeave={() => setHovered(null)}
            className={clsx(
              "relative flex flex-col justify-between rounded-lg border border-border-soft p-3 transition-transform",
              heatColor(r.daily_pct)
            )}
            style={{ transform: `scale(${scale})`, transformOrigin: "center" }}
          >
            <div className="flex items-center justify-between">
              <span className="font-display text-sm font-bold">{r.symbol}</span>
              <span className="font-mono-data text-[11px] text-text-dim">{fmtPct(r.daily_pct)}</span>
            </div>
            <div className="mt-2 font-mono-data text-[13px]">{fmtPrice(r.price)}</div>
            <div className="mt-1 flex items-center justify-between text-[10.5px] text-text-faint">
              <span>Vol {fmtNumber(r.volume)}</span>
              <span>Score {r.overall_score ?? "—"}</span>
            </div>
            {hovered === r.symbol && (
              <div className="absolute left-0 top-full z-20 mt-1 w-52 rounded-lg border border-border-soft bg-panel p-3 text-[11.5px] shadow-xl">
                <div className="mb-1 font-semibold">{r.bank}</div>
                <div className="grid grid-cols-2 gap-x-2 gap-y-1 text-text-dim">
                  <span>Market Cap</span>
                  <span className="text-right font-mono-data text-text">{fmtNumber(r.market_cap)}</span>
                  <span>RSI</span>
                  <span className="text-right font-mono-data text-text">{r.rsi?.toFixed(1) ?? "—"}</span>
                  <span>Risk Score</span>
                  <span className="text-right font-mono-data text-text">{r.risk_score ?? "—"}</span>
                  <span>Overall Score</span>
                  <span className="text-right font-mono-data text-text">{r.overall_score ?? "—"}</span>
                </div>
              </div>
            )}
          </Link>
        );
      })}
    </div>
  );
}
