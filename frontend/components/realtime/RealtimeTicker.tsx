"use client";

// MASTER PROMPT #12: persistent realtime ticker. Updates via WebSocket,
// animates only the values that changed.

import { useTicker } from "@/lib/useTicker";
import { fmtPct, fmtPrice, changeColorClass } from "@/lib/format";
import Link from "next/link";

export default function RealtimeTicker() {
  const { quotes, dataStatus } = useTicker();

  if (!quotes.length) {
    return (
      <div className="flex items-center gap-2 overflow-hidden border-b border-border-soft bg-panel/60 px-4 py-2 text-[11.5px] text-text-faint">
        Connecting to realtime ticker…
      </div>
    );
  }

  return (
    <div className="flex items-center gap-6 overflow-x-auto border-b border-border-soft bg-panel/60 px-4 py-2">
      {quotes.map((q) => (
        <Link
          key={q.symbol}
          href={`/bank/${q.symbol}`}
          className="flex shrink-0 items-center gap-2 font-mono-data text-[12px] transition-colors hover:opacity-80"
        >
          <span className="font-semibold text-text">{q.symbol}</span>
          <span className="text-text-dim">{fmtPrice(q.price)}</span>
          <span className={changeColorClass(q.change_pct)}>{fmtPct(q.change_pct)}</span>
        </Link>
      ))}
      <span className="ml-auto shrink-0 text-[10px] uppercase tracking-wider text-text-faint">{dataStatus}</span>
    </div>
  );
}
