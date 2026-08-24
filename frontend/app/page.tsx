// Executive Dashboard -- MASTER PROMPT #11. Server component: fetches
// sector overview + ranking from the FastAPI backend at request time.

import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import StatCard from "@/components/ui/StatCard";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import SectorHeatmap from "@/components/banks/SectorHeatmap";
import BankingGalaxyClient from "@/components/3d/BankingGalaxyClient";
import DataStatusBadge from "@/components/ui/DataStatusBadge";
import { api } from "@/lib/api";
import { fmtNumber, fmtPct, fmtPrice, changeColorClass } from "@/lib/format";
import type { RankingRow, SectorOverview } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  let overview: SectorOverview | null = null;
  let ranking: RankingRow[] = [];
  let error: string | null = null;

  try {
    [overview, ranking] = await Promise.all([api.sectorOverview() as Promise<SectorOverview>, api.ranking() as Promise<RankingRow[]>]);
  } catch (e: any) {
    error = e.message || "Failed to load sector data.";
  }

  const medianScore = (rows: RankingRow[], key: "overall_score" | "technical_score") => {
    const vals = rows.map((r) => r[key]).filter((v): v is number => v !== null).sort((a, b) => a - b);
    if (!vals.length) return null;
    const mid = Math.floor(vals.length / 2);
    return vals.length % 2 ? vals[mid] : (vals[mid - 1] + vals[mid]) / 2;
  };

  return (
    <div>
      <RealtimeHeader title="Commercial Banks — PSX NOVA" subtitle="Real-Time Intelligence" />

      <div className="p-6">
        {error && (
          <Panel className="mb-6 border-red/30 p-4 text-red">
            LIVE FEED UNAVAILABLE — {error}
          </Panel>
        )}

        {overview && (
          <>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <StatCard
                label="Banking Sector Performance"
                value={fmtPct(overview.sector_performance_pct)}
                accentClass={changeColorClass(overview.sector_performance_pct)}
                sub="Market-cap-weighted daily return"
              />
              <StatCard label="Sector Volume" value={fmtNumber(overview.sector_volume)} />
              <StatCard label="Number of Active Banks" value={overview.active_banks} />
              <StatCard
                label="Sector Breadth"
                value={`${overview.breadth.advancing}↑ / ${overview.breadth.declining}↓ / ${overview.breadth.unchanged}=`}
              />
              <StatCard
                label="Top Performer"
                value={overview.top_performer?.symbol ?? "—"}
                sub={overview.top_performer ? fmtPct(overview.top_performer.change_pct) : undefined}
                accentClass="text-green"
              />
              <StatCard
                label="Weakest Performer"
                value={overview.weakest_performer?.symbol ?? "—"}
                sub={overview.weakest_performer ? fmtPct(overview.weakest_performer.change_pct) : undefined}
                accentClass="text-red"
              />
              <StatCard label="Median Technical Score" value={medianScore(ranking, "technical_score")?.toFixed(1) ?? "—"} />
              <StatCard label="Median Overall Score" value={medianScore(ranking, "overall_score")?.toFixed(1) ?? "—"} />
            </div>

            <Panel className="mt-6">
              <PanelHeader title="Commercial Banks Heatmap" right={<DataStatusBadge status={overview.top_performer?.status || "DEMO"} />} />
              <SectorHeatmap rows={ranking} />
            </Panel>

            <Panel className="mt-6">
              <PanelHeader title="Banking Sector Galaxy (3D — supplementary view)" />
              <BankingGalaxyClient rows={ranking} />
            </Panel>

            <div className="mt-6 grid gap-6 lg:grid-cols-2">
              <Panel>
                <PanelHeader title="Bank Leaders" />
                <div className="divide-y divide-border-soft">
                  {[...ranking]
                    .sort((a, b) => (b.overall_score ?? -1) - (a.overall_score ?? -1))
                    .slice(0, 5)
                    .map((r) => (
                      <Link key={r.symbol} href={`/bank/${r.symbol}`} className="flex items-center justify-between px-4 py-3 hover:bg-panel-2">
                        <div>
                          <div className="font-semibold">{r.symbol}</div>
                          <div className="text-[11.5px] text-text-dim">{r.bank}</div>
                        </div>
                        <div className="text-right">
                          <div className="font-mono-data">{fmtPrice(r.price)}</div>
                          <div className={`font-mono-data text-[11.5px] ${changeColorClass(r.daily_pct)}`}>{fmtPct(r.daily_pct)}</div>
                        </div>
                        <div className="ml-4 rounded bg-panel-2 px-2 py-1 font-mono-data text-[12px]">{r.overall_score ?? "—"}</div>
                      </Link>
                    ))}
                </div>
              </Panel>

              <Panel>
                <PanelHeader title="Market Status" />
                <div className="space-y-3 p-4 text-[12.5px]">
                  <p className="text-text-dim">
                    Sector performance methodology: market-cap-weighted average of constituent daily % change; falls
                    back to a simple average if market caps are unavailable for any constituent.
                  </p>
                  <p className="text-text-dim">
                    All values on this page are provided by the active MarketDataProvider and tagged with their real
                    data status — see the badge in the header. Nothing here is fabricated.
                  </p>
                </div>
              </Panel>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
