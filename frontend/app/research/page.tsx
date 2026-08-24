// MASTER PROMPT #33: AI Research hub -- lists all banks, opens the AI
// Research tab of the canonical /bank/[symbol] page.

import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import type { RankingRow } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function ResearchPage() {
  const rows = ((await api.ranking().catch(() => [])) as RankingRow[]).sort((a, b) => (b.overall_score ?? -1) - (a.overall_score ?? -1));

  return (
    <div>
      <RealtimeHeader title="AI Research" subtitle="Structured-data-grounded research notes for every bank" />
      <div className="grid grid-cols-1 gap-3 p-6 sm:grid-cols-2 lg:grid-cols-3">
        {rows.map((r) => (
          <Link key={r.symbol} href={`/bank/${r.symbol}`}>
            <Panel className="p-4 hover:border-cyan/30">
              <div className="flex items-center justify-between">
                <span className="font-display font-bold">{r.symbol}</span>
                <span className="rounded bg-panel-2 px-2 py-0.5 font-mono-data text-[11px]">{r.overall_score ?? "—"}</span>
              </div>
              <div className="mt-1 text-[11.5px] text-text-dim">{r.bank}</div>
              <div className="mt-2 text-[11px] text-text-faint">{r.signal}</div>
            </Panel>
          </Link>
        ))}
      </div>
    </div>
  );
}
