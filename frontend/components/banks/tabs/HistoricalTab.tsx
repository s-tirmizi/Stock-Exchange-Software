"use client";

import { useEffect, useState } from "react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { api } from "@/lib/api";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import DataStatusBadge from "@/components/ui/DataStatusBadge";

export default function HistoricalTab({ symbol }: { symbol: string }) {
  const [hist, setHist] = useState<any>(null);

  useEffect(() => {
    api.history(symbol, "MAX").then(setHist);
  }, [symbol]);

  return (
    <Panel>
      <PanelHeader title="Historical Price (MAX available history)" right={hist && <DataStatusBadge status={hist.status} />} />
      <div className="h-80 p-4">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={hist?.bars || []}>
            <defs>
              <linearGradient id="histFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#49d3e8" stopOpacity={0.3} />
                <stop offset="100%" stopColor="#49d3e8" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#1a1e27" />
            <XAxis dataKey="date" hide />
            <YAxis domain={["auto", "auto"]} stroke="#5c6473" fontSize={11} />
            <Tooltip contentStyle={{ background: "#12151b", border: "1px solid #232834" }} />
            <Area type="monotone" dataKey="close" stroke="#49d3e8" fill="url(#histFill)" strokeWidth={1.5} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Panel>
  );
}
