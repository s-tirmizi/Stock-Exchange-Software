import { Panel } from "@/components/ui/Panel";
import type { BankProfile } from "@/lib/types";

// MASTER PROMPT #25: Bank Risk Profile -- Market/Credit/Liquidity/Capital/
// Profitability/Earnings/Asset Quality, each with score+metric+trend+
// explanation+source+date. Never invents a missing risk measure.
export default function RiskTab({ profile }: { profile: BankProfile }) {
  return (
    <div>
      <div className="mb-4 flex items-center gap-3">
        <span className="font-display text-2xl font-bold">{profile.risk_score ?? "—"}</span>
        <span className="text-[12.5px] text-text-dim">Composite risk score (0 = highest risk, 100 = lowest risk)</span>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        {profile.risk_factors.map((f) => (
          <Panel key={f.category} className="p-4">
            <div className="mb-1 flex items-center justify-between">
              <span className="font-display text-sm font-semibold">{f.category}</span>
              <span className="font-mono-data text-lg">{f.score ?? "—"}</span>
            </div>
            <div className="text-[11.5px] text-text-dim">
              {f.metric_name}: {f.metric_value !== null ? (Math.abs(f.metric_value) < 5 ? `${(f.metric_value * 100).toFixed(1)}%` : f.metric_value.toFixed(2)) : "Data unavailable"}
            </div>
            <p className="mt-2 text-[12px] text-text-dim">{f.explanation}</p>
            <div className="mt-2 flex justify-between text-[10.5px] text-text-faint">
              <span>Source: {f.source}</span>
              <span>{f.as_of ?? "—"}</span>
            </div>
          </Panel>
        ))}
      </div>
    </div>
  );
}
