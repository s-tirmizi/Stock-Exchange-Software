import { Panel, PanelHeader } from "@/components/ui/Panel";
import StatCard from "@/components/ui/StatCard";
import type { BankProfile } from "@/lib/types";

export default function DividendsTab({ profile }: { profile: BankProfile }) {
  const f = profile.fundamentals;
  const history: { period: string; dividend_per_share: number }[] = f?.dividend_history || [];

  return (
    <div>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
        <StatCard label="Dividend Per Share" value={f?.dividend_per_share?.toFixed(2) ?? "—"} />
        <StatCard label="Dividend Yield" value={profile.valuation.dividend_yield !== null ? `${(profile.valuation.dividend_yield * 100).toFixed(2)}%` : "—"} />
        <StatCard label="Dividend Score" value={profile.score.components.dividend ?? "—"} />
      </div>
      <Panel className="mt-6">
        <PanelHeader title="Dividend History" />
        {history.length ? (
          <table className="w-full p-4 font-mono-data text-[12.5px]">
            <thead className="text-text-faint">
              <tr>
                <th className="px-4 pb-1 text-left">Period</th>
                <th className="px-4 pb-1 text-right">Dividend / Share</th>
              </tr>
            </thead>
            <tbody>
              {history.map((h) => (
                <tr key={h.period} className="border-t border-border-soft">
                  <td className="px-4 py-1.5">{h.period}</td>
                  <td className="px-4 py-1.5 text-right">{h.dividend_per_share.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="p-4 text-[12.5px] text-text-faint">Data unavailable.</div>
        )}
      </Panel>
    </div>
  );
}
