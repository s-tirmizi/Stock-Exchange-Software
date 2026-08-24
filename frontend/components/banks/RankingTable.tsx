"use client";

// MASTER PROMPT #15: Bank Ranking table -- sortable, filterable,
// searchable, sticky header, click row -> canonical /bank/[symbol].

import { useMemo, useState } from "react";
import Link from "next/link";
import { Panel } from "@/components/ui/Panel";
import { fmtNumber, fmtPct, fmtPrice, changeColorClass } from "@/lib/format";
import type { RankingRow } from "@/lib/types";

const COLUMNS: { key: keyof RankingRow; label: string }[] = [
  { key: "rank", label: "Rank" },
  { key: "symbol", label: "Symbol" },
  { key: "bank", label: "Bank" },
  { key: "price", label: "Price" },
  { key: "daily_pct", label: "Daily %" },
  { key: "volume", label: "Volume" },
  { key: "market_cap", label: "Market Cap" },
  { key: "rsi", label: "RSI" },
  { key: "volatility", label: "Volatility" },
  { key: "technical_score", label: "Technical" },
  { key: "fundamental_score", label: "Fundamental" },
  { key: "valuation_score", label: "Valuation" },
  { key: "risk_score", label: "Risk" },
  { key: "dividend_score", label: "Dividend" },
  { key: "overall_score", label: "Overall" },
  { key: "signal", label: "Signal" },
];

export default function RankingTable({ rows }: { rows: RankingRow[] }) {
  const [search, setSearch] = useState("");
  const [sortKey, setSortKey] = useState<keyof RankingRow>("overall_score");
  const [sortDir, setSortDir] = useState<1 | -1>(-1);

  const filtered = useMemo(() => {
    let out = rows.filter((r) => r.symbol.toLowerCase().includes(search.toLowerCase()) || r.bank.toLowerCase().includes(search.toLowerCase()));
    out = [...out].sort((a, b) => {
      const av = a[sortKey],
        bv = b[sortKey];
      if (av === null || av === undefined) return 1;
      if (bv === null || bv === undefined) return -1;
      if (typeof av === "string") return sortDir * String(av).localeCompare(String(bv));
      return sortDir * ((av as number) - (bv as number));
    });
    return out;
  }, [rows, search, sortKey, sortDir]);

  const toggleSort = (key: keyof RankingRow) => {
    if (sortKey === key) setSortDir((d) => (d === 1 ? -1 : 1));
    else {
      setSortKey(key);
      setSortDir(-1);
    }
  };

  return (
    <Panel>
      <div className="border-b border-border-soft p-3">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search symbol or bank name…"
          className="w-full max-w-xs rounded border border-border-soft bg-panel-2 px-3 py-1.5 text-[12.5px] outline-none focus:border-cyan/40"
        />
      </div>
      <div className="max-h-[70vh] overflow-auto">
        <table className="w-full font-mono-data text-[12px]">
          <thead className="sticky top-0 z-10 bg-panel">
            <tr>
              {COLUMNS.map((c) => (
                <th
                  key={c.key}
                  onClick={() => toggleSort(c.key)}
                  className="cursor-pointer whitespace-nowrap px-3 py-2 text-left text-[10.5px] uppercase tracking-wide text-text-faint hover:text-text"
                >
                  {c.label}
                  {sortKey === c.key && (sortDir === 1 ? " ▲" : " ▼")}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filtered.map((r) => (
              <tr key={r.symbol} className="border-t border-border-soft hover:bg-panel-2">
                <td className="px-3 py-2">{r.rank}</td>
                <td className="px-3 py-2 font-semibold">
                  <Link href={`/bank/${r.symbol}`} className="hover:text-cyan">
                    {r.symbol}
                  </Link>
                </td>
                <td className="px-3 py-2 text-text-dim">{r.bank}</td>
                <td className="px-3 py-2">{fmtPrice(r.price)}</td>
                <td className={`px-3 py-2 ${changeColorClass(r.daily_pct)}`}>{fmtPct(r.daily_pct)}</td>
                <td className="px-3 py-2">{fmtNumber(r.volume)}</td>
                <td className="px-3 py-2">{fmtNumber(r.market_cap)}</td>
                <td className="px-3 py-2">{r.rsi?.toFixed(1) ?? "—"}</td>
                <td className="px-3 py-2">{r.volatility !== null ? `${(r.volatility * 100).toFixed(1)}%` : "—"}</td>
                <td className="px-3 py-2">{r.technical_score ?? "—"}</td>
                <td className="px-3 py-2">{r.fundamental_score ?? "—"}</td>
                <td className="px-3 py-2">{r.valuation_score ?? "—"}</td>
                <td className="px-3 py-2">{r.risk_score ?? "—"}</td>
                <td className="px-3 py-2">{r.dividend_score ?? "—"}</td>
                <td className="px-3 py-2 font-semibold text-cyan">{r.overall_score ?? "—"}</td>
                <td className="px-3 py-2 text-text-dim">{r.signal}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Panel>
  );
}
