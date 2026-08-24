"use client";

// MASTER PROMPT: Watchlist -- click any bank -> canonical /bank/[symbol].
// Persisted client-side (localStorage) since this scaffold has no auth/user
// system; the backend Watchlist model (see database) is ready for a real
// per-user implementation once auth is added.

import { useEffect, useState } from "react";
import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import { fmtNumber, fmtPct, fmtPrice, changeColorClass } from "@/lib/format";
import type { BankConstituent, RankingRow } from "@/lib/types";

const STORAGE_KEY = "psx-nova-watchlist";

export default function WatchlistPage() {
  const [banks, setBanks] = useState<BankConstituent[]>([]);
  const [watchlist, setWatchlist] = useState<string[]>([]);
  const [rows, setRows] = useState<RankingRow[]>([]);

  useEffect(() => {
    api.banks().then((r) => setBanks(r as BankConstituent[]));
    api.ranking().then((r) => setRows(r as RankingRow[]));
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      setWatchlist(stored ? JSON.parse(stored) : ["HBL", "MEBL"]);
    } catch {
      setWatchlist(["HBL", "MEBL"]);
    }
  }, []);

  const toggle = (symbol: string) => {
    setWatchlist((prev) => {
      const next = prev.includes(symbol) ? prev.filter((s) => s !== symbol) : [...prev, symbol];
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  };

  const watched = rows.filter((r) => watchlist.includes(r.symbol));

  return (
    <div>
      <RealtimeHeader title="Watchlist" />
      <div className="p-6">
        <Panel className="mb-6 p-4">
          <div className="mb-2 text-[11.5px] uppercase tracking-wide text-text-faint">Add / remove banks</div>
          <div className="flex flex-wrap gap-2">
            {banks.map((b) => (
              <button
                key={b.symbol}
                onClick={() => toggle(b.symbol)}
                className={`rounded px-3 py-1.5 font-mono-data text-[12px] ${
                  watchlist.includes(b.symbol) ? "bg-cyan/15 text-cyan" : "bg-panel-2 text-text-dim"
                }`}
              >
                {b.symbol}
              </button>
            ))}
          </div>
        </Panel>

        <Panel>
          <div className="divide-y divide-border-soft">
            {watched.map((r) => (
              <Link key={r.symbol} href={`/bank/${r.symbol}`} className="flex items-center justify-between px-4 py-3 hover:bg-panel-2">
                <div>
                  <div className="font-semibold">{r.symbol}</div>
                  <div className="text-[11.5px] text-text-dim">{r.bank}</div>
                </div>
                <div className="text-right">
                  <div className="font-mono-data">{fmtPrice(r.price)}</div>
                  <div className={`font-mono-data text-[11.5px] ${changeColorClass(r.daily_pct)}`}>{fmtPct(r.daily_pct)}</div>
                </div>
                <div className="ml-4 text-[11.5px] text-text-faint">Vol {fmtNumber(r.volume)}</div>
                <div className="ml-4 rounded bg-panel-2 px-2 py-1 font-mono-data text-[12px]">{r.overall_score ?? "—"}</div>
              </Link>
            ))}
            {watched.length === 0 && <div className="px-4 py-6 text-center text-text-faint">Your watchlist is empty.</div>}
          </div>
        </Panel>
      </div>
    </div>
  );
}
