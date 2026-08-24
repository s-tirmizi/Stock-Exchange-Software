"use client";

import { useEffect, useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { api } from "@/lib/api";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import StatCard from "@/components/ui/StatCard";
import type { BankProfile } from "@/lib/types";

const TIMEFRAMES = ["1D", "1W", "1M", "3M", "6M", "1Y", "3Y", "5Y", "MAX"];

export default function TechnicalTab({ symbol, profile }: { symbol: string; profile: BankProfile }) {
  const [period, setPeriod] = useState("1Y");
  const [bars, setBars] = useState<any[]>([]);

  useEffect(() => {
    api.history(symbol, period).then((h: any) => setBars(h.bars || []));
  }, [symbol, period]);

  const t = profile.technicals;

  return (
    <div>
      <div className="mb-4 flex flex-wrap gap-1.5">
        {TIMEFRAMES.map((tf) => (
          <button
            key={tf}
            onClick={() => setPeriod(tf)}
            className={`rounded px-2.5 py-1 font-mono-data text-[11px] ${period === tf ? "bg-cyan/15 text-cyan" : "bg-panel-2 text-text-dim"}`}
          >
            {tf}
          </button>
        ))}
      </div>

      <Panel className="mb-6">
        <PanelHeader title={`Price — ${period}`} />
        <div className="h-72 p-4">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={bars}>
              <CartesianGrid stroke="#1a1e27" />
              <XAxis dataKey="date" hide />
              <YAxis domain={["auto", "auto"]} stroke="#5c6473" fontSize={11} />
              <Tooltip contentStyle={{ background: "#12151b", border: "1px solid #232834" }} />
              <Line type="monotone" dataKey="close" stroke="#49d3e8" dot={false} strokeWidth={1.5} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Panel>

      {t ? (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <StatCard label="RSI (14)" value={t.rsi_14?.toFixed(1) ?? "—"} />
          <StatCard label="MACD" value={t.macd?.toFixed(2) ?? "—"} sub={`Signal ${t.macd_signal?.toFixed(2) ?? "—"}`} />
          <StatCard label="SMA20 / 50 / 200" value={`${t.sma20?.toFixed(1) ?? "—"} / ${t.sma50?.toFixed(1) ?? "—"} / ${t.sma200?.toFixed(1) ?? "—"}`} />
          <StatCard label="Bollinger Bands" value={`${t.bb_lower?.toFixed(1) ?? "—"} – ${t.bb_upper?.toFixed(1) ?? "—"}`} />
          <StatCard label="Stochastic %K/%D" value={`${t.stoch_k?.toFixed(1) ?? "—"} / ${t.stoch_d?.toFixed(1) ?? "—"}`} />
          <StatCard label="ATR (14)" value={t.atr_14?.toFixed(2) ?? "—"} />
          <StatCard label="Relative Volume" value={t.relative_volume?.toFixed(2) ?? "—"} />
          <StatCard label="20D Momentum" value={t.momentum_20d !== null ? `${(t.momentum_20d * 100).toFixed(2)}%` : "—"} />
          <StatCard label="Annualized Volatility" value={t.volatility_annualized !== null ? `${(t.volatility_annualized * 100).toFixed(1)}%` : "—"} />
          <StatCard label="Max Drawdown" value={t.max_drawdown !== null ? `${(t.max_drawdown * 100).toFixed(1)}%` : "—"} />
          <StatCard label="Sharpe Ratio" value={t.sharpe_ratio?.toFixed(2) ?? "—"} />
          <StatCard label="Trend Strength" value={t.trend_strength ?? "—"} />
        </div>
      ) : (
        <div className="text-text-faint">Data unavailable.</div>
      )}
    </div>
  );
}
