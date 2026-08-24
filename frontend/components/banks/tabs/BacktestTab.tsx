"use client";

import { useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { api } from "@/lib/api";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import StatCard from "@/components/ui/StatCard";

export default function BacktestTab({ symbol }: { symbol: string }) {
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [rebalance, setRebalance] = useState("monthly");

  const run = async () => {
    setLoading(true);
    try {
      const r = await api.backtest({ universe: symbol, rebalance, start_date: "2024-01-01", top_n: 1 });
      setResult(r);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <select value={rebalance} onChange={(e) => setRebalance(e.target.value)} className="rounded border border-border-soft bg-panel-2 px-3 py-1.5 text-[12.5px]">
          <option value="daily">Daily rebalance</option>
          <option value="weekly">Weekly rebalance</option>
          <option value="monthly">Monthly rebalance</option>
        </select>
        <button onClick={run} disabled={loading} className="rounded bg-cyan/15 px-4 py-1.5 text-[12.5px] font-medium text-cyan hover:bg-cyan/25">
          {loading ? "Running…" : "Run Backtest"}
        </button>
      </div>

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
            <div className="h-64 p-4">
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
          <p className="mt-3 text-[11px] text-text-faint">
            Walk-forward, point-in-time signal (no look-ahead): each rebalance only uses bars available as of that
            date. Past performance is not indicative of future results.
          </p>
        </>
      )}
    </div>
  );
}
