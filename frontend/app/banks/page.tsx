import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import { fmtNumber, fmtPct, fmtPrice, changeColorClass } from "@/lib/format";
import type { RankingRow } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function BanksPage() {
  let rows: RankingRow[] = [];
  try {
    rows = (await api.ranking()) as RankingRow[];
  } catch {
    rows = [];
  }

  return (
    <div>
      <RealtimeHeader title="Banks" subtitle="Every canonical bank page routes through /bank/[symbol]" />
      <div className="grid grid-cols-1 gap-3 p-6 sm:grid-cols-2 lg:grid-cols-4">
        {rows.map((r) => (
          <Link key={r.symbol} href={`/bank/${r.symbol}`}>
            <Panel className="p-4 transition-colors hover:border-cyan/30">
              <div className="flex items-center justify-between">
                <span className="font-display text-base font-bold">{r.symbol}</span>
                <span className={`font-mono-data text-[12.5px] ${changeColorClass(r.daily_pct)}`}>{fmtPct(r.daily_pct)}</span>
              </div>
              <div className="mt-1 text-[11.5px] text-text-dim">{r.bank}</div>
              <div className="mt-3 font-mono-data text-lg">{fmtPrice(r.price)}</div>
              <div className="mt-2 flex justify-between text-[11px] text-text-faint">
                <span>Vol {fmtNumber(r.volume)}</span>
                <span>Score {r.overall_score ?? "—"}</span>
              </div>
            </Panel>
          </Link>
        ))}
      </div>
    </div>
  );
}
