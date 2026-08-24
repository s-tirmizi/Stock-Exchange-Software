"use client";

import { useEffect, useState } from "react";
import StatCard from "@/components/ui/StatCard";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import type { BankProfile, RankingRow } from "@/lib/types";

export default function ValuationTab({ symbol, profile }: { symbol: string; profile: BankProfile }) {
  const v = profile.valuation;
  const [peers, setPeers] = useState<RankingRow[]>([]);

  useEffect(() => {
    api.ranking().then((r) => setPeers(r as RankingRow[])).catch(() => setPeers([]));
  }, []);

  const median = (vals: number[]) => {
    const s = [...vals].sort((a, b) => a - b);
    if (!s.length) return null;
    const mid = Math.floor(s.length / 2);
    return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
  };

  return (
    <div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatCard label="P/E" value={v.pe?.toFixed(2) ?? "—"} />
        <StatCard label="P/B" value={v.pb?.toFixed(2) ?? "—"} />
        <StatCard label="Dividend Yield" value={v.dividend_yield !== null ? `${(v.dividend_yield * 100).toFixed(2)}%` : "—"} />
        <StatCard label="Market Cap" value={v.market_cap ? v.market_cap.toLocaleString() : "—"} />
      </div>

      <Panel className="mt-6">
        <PanelHeader title={`${symbol} vs. Banking Median`} />
        <div className="grid grid-cols-2 gap-4 p-4 text-[12.5px]">
          <div>
            <div className="text-text-faint">{symbol} P/E</div>
            <div className="font-mono-data text-lg">{v.pe?.toFixed(2) ?? "—"}</div>
            <div className="mt-1 text-text-faint">Banking Median P/E: {median(peers.map((p) => p.valuation_score ?? 0).filter(Boolean))?.toFixed(1) ?? "—"}</div>
          </div>
          <div>
            <div className="text-text-faint">{symbol} P/B</div>
            <div className="font-mono-data text-lg">{v.pb?.toFixed(2) ?? "—"}</div>
          </div>
        </div>
        <p className="px-4 pb-4 text-[11.5px] text-text-faint">
          Full peer P/E and P/B percentile data is available on the Compare Banks page across the current selection.
        </p>
      </Panel>
    </div>
  );
}
