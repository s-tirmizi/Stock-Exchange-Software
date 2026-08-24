import StatCard from "@/components/ui/StatCard";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import type { BankProfile } from "@/lib/types";
import { fmtNumber, fmtPct, fmtPrice, changeColorClass } from "@/lib/format";

export default function OverviewTab({ profile }: { profile: BankProfile }) {
  const { quote, score } = profile;
  return (
    <div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatCard label="Price" value={fmtPrice(quote.price)} accentClass={changeColorClass(quote.change_pct)} sub={fmtPct(quote.change_pct)} />
        <StatCard label="Daily Change" value={fmtPct(quote.change_pct)} accentClass={changeColorClass(quote.change_pct)} />
        <StatCard label="Market Cap" value={fmtNumber(quote.market_cap)} />
        <StatCard label="Volume" value={fmtNumber(quote.volume)} />
        <StatCard label="Overall Score" value={score.overall ?? "—"} sub={score.label} />
        <StatCard label="Technical Score" value={score.components.technical ?? "—"} />
        <StatCard label="Fundamental Score" value={score.components.fundamental ?? "—"} />
        <StatCard label="Risk Score" value={score.components.risk ?? "—"} />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Panel>
          <PanelHeader title="Why This Score?" />
          <div className="space-y-3 p-4">
            <div>
              <div className="mb-1.5 text-[11.5px] font-semibold uppercase tracking-wide text-green">Positive factors</div>
              <ul className="space-y-1 text-[12.5px] text-text-dim">
                {profile.positive_factors.length ? profile.positive_factors.map((f, i) => <li key={i}>+ {f}</li>) : <li>Data unavailable.</li>}
              </ul>
            </div>
            <div>
              <div className="mb-1.5 text-[11.5px] font-semibold uppercase tracking-wide text-red">Negative factors</div>
              <ul className="space-y-1 text-[12.5px] text-text-dim">
                {profile.negative_factors.length ? profile.negative_factors.map((f, i) => <li key={i}>- {f}</li>) : <li>Data unavailable.</li>}
              </ul>
            </div>
          </div>
        </Panel>

        <Panel>
          <PanelHeader title="Score Components" />
          <div className="space-y-2 p-4">
            {Object.entries(score.components).map(([k, v]) => (
              <div key={k} className="flex items-center gap-3">
                <span className="w-32 shrink-0 text-[11.5px] capitalize text-text-dim">{k.replace("_", " ")}</span>
                <div className="h-1.5 flex-1 rounded-full bg-panel-2">
                  <div className="h-1.5 rounded-full bg-cyan" style={{ width: `${v ?? 0}%` }} />
                </div>
                <span className="w-8 text-right font-mono-data text-[12px]">{v ?? "—"}</span>
              </div>
            ))}
          </div>
        </Panel>
      </div>
    </div>
  );
}
