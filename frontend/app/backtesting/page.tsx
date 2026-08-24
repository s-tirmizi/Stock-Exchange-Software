"use client";

// MASTER PROMPT #51: full sector backtesting console.

import { useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import StatCard from "@/components/ui/StatCard";
import { api } from "@/lib/api";

export default function BacktestingPage() {
  const [rebalance, setRebalance] = useState("monthly");
  const [topN, setTopN] = useState(3);
  const [startDate, setStartDate] = useState("2023-06-01");
  const [cost, setCost] = useState(5);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const run = async () => {
    setLoading(true);
    try {
      const r = await api.backtest({ rebalance, top_n: topN, start_date: startDate, transaction_cost_bps: cost });
      setResult(r);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <RealtimeHeader title="Backtesting" subtitle="Universe: Commercial Banks — technical momentum strategy" />
      <div className="p-6">
        <Panel className="mb-6 p-4">
          <div className="flex flex-wrap items-end gap-4">
            <label className="flex flex-col gap-1 text-[11px] text-text-faint">
              Rebalance
              <select value={rebalance} onChange={(e) => setRebalance(e.target.value)} className="rounded border border-border-soft bg-panel-2 px-2 py-1.5 text-[12.5px]">
                <option value="daily">Daily</option>
                <option value="weekly">Weekly</option>
                <option value="monthly">Monthly</option>
              </select>
            </label>
            <label className="flex flex-col gap-1 text-[11px] text-text-faint">
              Top N holdings
              <input type="number" min={1} max={8} value={topN} onChange={(e) => setTopN(Number(e.target.value))} className="w-20 rounded border border-border-soft bg-panel-2 px-2 py-1.5 text-[12.5px]" />
            </label>
            <label className="flex flex-col gap-1 text-[11px] text-text-faint">
              Start Date
              <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="rounded border border-border-soft bg-panel-2 px-2 py-1.5 text-[12.5px]" />
            </label>
            <label className="flex flex-col gap-1 text-[11px] text-text-faint">
              Transaction Cost (bps)
              <input type="number" value={cost} onChange={(e) => setCost(Number(e.target.value))} className="w-24 rounded border border-border-soft bg-panel-2 px-2 py-1.5 text-[12.5px]" />
            </label>
            <button onClick={run} disabled={loading} className="rounded bg-cyan/15 px-4 py-1.5 text-[12.5px] font-medium text-cyan hover:bg-cyan/25">
              {loading ? "Running…" : "Run Backtest"}
            </button>
          </div>
        </Panel>

        {result && (
          <>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <StatCard label="CAGR" value={result.cagr !== null ? `${(result.cagr * 100).toFixed(1)}%` : "—"} />
              <StatCard label="Total Return" value={result.total_return !== null ? `${(result.total_return * 100).toFixed(1)}%` : "—"} />
              <StatCard label="Sharpe" value={result.sharpe?.toFixed(2) ?? "—"} />
              <StatCard label="Sortino" value={result.sortino?.toFixed(2) ?? "—"} />
              <StatCard label="Max Drawdown" value={result.max_drawdown !== null ? `${(result.max_drawdown * 100).toFixed(1)}%` : "—"} />
              <StatCard label="Volatility" value={result.volatility !== null ? `${(result.volatility * 100).toFixed(1)}%` : "—"} />
              <StatCard label="Turnover" value={result.turnover ?? "—"} />
              <StatCard label="Win Rate" value={result.win_rate !== null ? `${(result.win_rate * 100).toFixed(1)}%` : "—"} />
            </div>
            <Panel className="mt-6">
              <PanelHeader title="Equity Curve" />
              <div className="h-80 p-4">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={result.equity_curve}>
                    <CartesianGrid stroke="#1a1e27" />
                    <XAxis dataKey="date" hide />
                    <YAxis domain={["auto", "auto"]} stroke="#5c6473" fontSize={11} />
                    <Tooltip contentStyle={{ background: "#12151b", border: "1px solid #232834" }} />
                    <Line type="monotone" dataKey="equity" stroke="#34d999" dot={false} strokeWidth={1.5} />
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
