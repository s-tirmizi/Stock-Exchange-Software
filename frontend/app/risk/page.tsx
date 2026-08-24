// MASTER PROMPT nav item "Bank Risk" -- sector-wide risk overview.

import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import type { BankConstituent } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function RiskPage() {
  const banks = (await api.banks().catch(() => [])) as BankConstituent[];
  const profiles = await Promise.all(banks.map((b) => api.bank(b.symbol).catch(() => null)));

  return (
    <div>
      <RealtimeHeader title="Bank Risk" subtitle="Composite risk score across the Commercial Banks universe" />
      <div className="grid grid-cols-1 gap-3 p-6 sm:grid-cols-2 lg:grid-cols-4">
        {profiles.filter(Boolean).map((p: any) => (
          <Link key={p.symbol} href={`/bank/${p.symbol}`}>
            <Panel className="p-4 hover:border-cyan/30">
              <div className="flex items-center justify-between">
                <span className="font-display font-bold">{p.symbol}</span>
                <span className="font-mono-data text-lg">{p.risk_score ?? "—"}</span>
              </div>
              <div className="mt-2 space-y-1">
                {p.risk_factors?.slice(0, 3).map((f: any) => (
                  <div key={f.category} className="flex justify-between text-[11px] text-text-dim">
                    <span>{f.category}</span>
                    <span>{f.score ?? "—"}</span>
                  </div>
                ))}
              </div>
            </Panel>
          </Link>
        ))}
      </div>
    </div>
  );
}
