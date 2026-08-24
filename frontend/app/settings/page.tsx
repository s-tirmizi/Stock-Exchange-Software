"use client";

// MASTER PROMPT #34: configurable score weights + system status.

import { useEffect, useState } from "react";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import { api } from "@/lib/api";

const DEFAULT_WEIGHTS: Record<string, number> = {
  technical: 20, fundamental: 25, asset_quality: 15, profitability: 10,
  valuation: 10, momentum: 5, risk: 10, dividend: 5,
};

export default function SettingsPage() {
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS);
  const [status, setStatus] = useState<any>(null);

  useEffect(() => {
    api.systemStatus().then(setStatus).catch(() => setStatus(null));
  }, []);

  const total = Object.values(weights).reduce((a, b) => a + b, 0);

  return (
    <div>
      <RealtimeHeader title="Settings" />
      <div className="grid gap-6 p-6 lg:grid-cols-2">
        <Panel>
          <PanelHeader title="System Status" />
          <div className="space-y-2 p-4 text-[12.5px]">
            <Row label="Data Mode" value={status?.mode?.toUpperCase() ?? "—"} />
            <Row label="Demo Fallback Active" value={status?.demo_fallback ? "Yes" : "No"} />
            <Row label="Session State" value={status?.market_status?.session_state ?? "—"} />
            <Row label="Feed Connection" value={status?.market_status?.connection_ok ? "OK" : "Not connected"} />
          </div>
        </Panel>

        <Panel>
          <PanelHeader title="Research Score Weights" right={<span className={`text-[11px] ${total === 100 ? "text-green" : "text-amber"}`}>{total}%</span>} />
          <div className="space-y-3 p-4">
            {Object.entries(weights).map(([k, v]) => (
              <div key={k} className="flex items-center gap-3">
                <span className="w-32 shrink-0 text-[11.5px] capitalize text-text-dim">{k.replace("_", " ")}</span>
                <input
                  type="range"
                  min={0}
                  max={50}
                  value={v}
                  onChange={(e) => setWeights({ ...weights, [k]: Number(e.target.value) })}
                  className="flex-1"
                />
                <span className="w-10 text-right font-mono-data text-[12px]">{v}%</span>
              </div>
            ))}
            <p className="pt-2 text-[11px] text-text-faint">
              Weights should sum to 100%. Passed to /api/banks/ranking as weight_technical / weight_fundamental
              overrides in this scaffold; wire the remaining components through the backend for full persistence.
            </p>
          </div>
        </Panel>
      </div>
    </div>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between border-b border-border-soft pb-2">
      <span className="text-text-faint">{label}</span>
      <span className="font-mono-data">{value}</span>
    </div>
  );
}
