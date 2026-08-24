"use client";

// MASTER PROMPT #39: Compare Banks -- select 2-8, comparison matrix +
// normalized performance chart.

import { useEffect, useState } from "react";
import Link from "next/link";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from "recharts";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import type { BankConstituent } from "@/lib/types";

const COLORS = ["#49d3e8", "#34d999", "#9c8dff", "#ffb454", "#ff5f6d", "#d9b86a", "#9aa3b2", "#e9edf3"];

const FIELDS: { key: string; label: string; pct?: boolean }[] = [
  { key: "price", label: "Price" },
  { key: "market_cap", label: "Market Cap" },
  { key: "pe", label: "P/E" },
  { key: "pb", label: "P/B" },
  { key: "roe", label: "ROE", pct: true },
  { key: "roa", label: "ROA", pct: true },
  { key: "dividend_yield", label: "Dividend Yield", pct: true },
  { key: "nim", label: "NIM", pct: true },
  { key: "casa_ratio", label: "CASA Ratio", pct: true },
  { key: "advances_growth", label: "Advances Growth", pct: true },
  { key: "deposit_growth", label: "Deposit Growth", pct: true },
  { key: "npl_ratio", label: "NPL", pct: true },
  { key: "npl_coverage_ratio", label: "NPL Coverage", pct: true },
  { key: "capital_adequacy_ratio", label: "Capital Adequacy", pct: true },
  { key: "technical_score", label: "Technical Score" },
  { key: "fundamental_score", label: "Fundamental Score" },
  { key: "overall_score", label: "Overall Score" },
  { key: "risk_score", label: "Risk Score" },
];

export default function ComparePage() {
  const [banks, setBanks] = useState<BankConstituent[]>([]);
  const [selected, setSelected] = useState<string[]>(["HBL", "MEBL", "UBL"]);
  const [matrix, setMatrix] = useState<any>(null);
  const [chartData, setChartData] = useState<any[]>([]);

  useEffect(() => {
    api.banks().then((r) => setBanks(r as BankConstituent[]));
  }, []);

  const toggle = (symbol: string) => {
    setSelected((prev) => (prev.includes(symbol) ? prev.filter((s) => s !== symbol) : prev.length < 8 ? [...prev, symbol] : prev));
  };

  const run = async () => {
    if (selected.length < 2) return;
    const m = await api.compare(selected);
    setMatrix(m);

    // normalized performance chart (rebased to 100 at series start)
    const histories = await Promise.all(selected.map((s) => api.history(s, "1Y")));
    const merged: Record<string, any> = {};
    histories.forEach((h: any, idx) => {
      const bars = h.bars || [];
      const base = bars[0]?.close;
      bars.forEach((b: any) => {
        merged[b.date] = merged[b.date] || { date: b.date };
        merged[b.date][selected[idx]] = base ? (b.close / base) * 100 : null;
      });
    });
    setChartData(Object.values(merged).sort((a: any, b: any) => (a.date > b.date ? 1 : -1)));
  };

  return (
    <div>
      <RealtimeHeader title="Compare Banks" subtitle="Select 2-8 banks" />
      <div className="p-6">
        <Panel className="mb-6 p-4">
          <div className="flex flex-wrap gap-2">
            {banks.map((b) => (
              <button
                key={b.symbol}
                onClick={() => toggle(b.symbol)}
                className={`rounded px-3 py-1.5 font-mono-data text-[12px] ${
                  selected.includes(b.symbol) ? "bg-cyan/15 text-cyan" : "bg-panel-2 text-text-dim"
                }`}
              >
                {b.symbol}
              </button>
            ))}
          </div>
          <button onClick={run} className="mt-3 rounded bg-cyan/15 px-4 py-1.5 text-[12.5px] font-medium text-cyan hover:bg-cyan/25">
            Compare
          </button>
        </Panel>

        {matrix && (
          <>
            <Panel className="mb-6 overflow-x-auto">
              <PanelHeader title="Comparison Matrix" />
              <table className="w-full font-mono-data text-[12px]">
                <thead>
                  <tr>
                    <th className="px-4 py-2 text-left text-text-faint">Metric</th>
                    {matrix.rows.map((r: any) => (
                      <th key={r.symbol} className="px-4 py-2 text-right">
                        <Link href={`/bank/${r.symbol}`} className="hover:text-cyan">
                          {r.symbol}
                        </Link>
                      </th>
                    ))}
                    <th className="px-4 py-2 text-right text-text-faint">Sector Median</th>
                  </tr>
                </thead>
                <tbody>
                  {FIELDS.map((f) => (
                    <tr key={f.key} className="border-t border-border-soft">
                      <td className="px-4 py-1.5 text-text-dim">{f.label}</td>
                      {matrix.rows.map((r: any) => (
                        <td key={r.symbol} className="px-4 py-1.5 text-right">
                          {formatVal(r[f.key], f.pct)}
                        </td>
                      ))}
                      <td className="px-4 py-1.5 text-right text-text-faint">{formatVal(matrix.sector_medians[f.key], f.pct)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Panel>

            <Panel>
              <PanelHeader title="Normalized Performance (rebased to 100)" />
              <div className="h-80 p-4">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <CartesianGrid stroke="#1a1e27" />
                    <XAxis dataKey="date" hide />
                    <YAxis domain={["auto", "auto"]} stroke="#5c6473" fontSize={11} />
                    <Tooltip contentStyle={{ background: "#12151b", border: "1px solid #232834" }} />
                    <Legend />
                    {selected.map((s, i) => (
                      <Line key={s} type="monotone" dataKey={s} stroke={COLORS[i % COLORS.length]} dot={false} strokeWidth={1.5} />
                    ))}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </Panel>
          </>
        )}
      </div>
    </div>
  );
}

function formatVal(v: number | null | undefined, pct?: boolean) {
  if (v === null || v === undefined) return "—";
  if (pct) return `${(v * 100).toFixed(1)}%`;
  return typeof v === "number" ? v.toFixed(2) : v;
}
