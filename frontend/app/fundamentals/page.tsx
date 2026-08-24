// MASTER PROMPT nav item "Bank Fundamentals" -- sector-wide fundamentals
// table; each row still routes to the canonical /bank/[symbol] page for
// the full Fundamentals tab.

import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import type { BankConstituent } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function FundamentalsPage() {
  const banks = (await api.banks().catch(() => [])) as BankConstituent[];
  const profiles = await Promise.all(banks.map((b) => api.bank(b.symbol).catch(() => null)));

  return (
    <div>
      <RealtimeHeader title="Bank Fundamentals" subtitle="Sector-wide banking fundamentals -- click a bank for full detail" />
      <div className="p-6">
        <Panel className="overflow-x-auto">
          <table className="w-full font-mono-data text-[12px]">
            <thead className="text-[10.5px] uppercase tracking-wide text-text-faint">
              <tr>
                <th className="px-4 py-2 text-left">Symbol</th>
                <th className="px-4 py-2 text-right">EPS</th>
                <th className="px-4 py-2 text-right">NII</th>
                <th className="px-4 py-2 text-right">PAT</th>
                <th className="px-4 py-2 text-right">NIM</th>
                <th className="px-4 py-2 text-right">CASA</th>
                <th className="px-4 py-2 text-right">NPL</th>
                <th className="px-4 py-2 text-right">ROE</th>
              </tr>
            </thead>
            <tbody>
              {profiles.filter(Boolean).map((p: any) => (
                <tr key={p.symbol} className="border-t border-border-soft hover:bg-panel-2">
                  <td className="px-4 py-2 font-semibold">
                    <Link href={`/bank/${p.symbol}`} className="hover:text-cyan">
                      {p.symbol}
                    </Link>
                  </td>
                  <td className="px-4 py-2 text-right">{p.fundamentals?.eps?.toFixed(2) ?? "—"}</td>
                  <td className="px-4 py-2 text-right">{p.fundamentals?.net_interest_income?.toLocaleString() ?? "—"}</td>
                  <td className="px-4 py-2 text-right">{p.fundamentals?.profit_after_tax?.toLocaleString() ?? "—"}</td>
                  <td className="px-4 py-2 text-right">{p.kpis?.nim !== null ? `${(p.kpis.nim * 100).toFixed(1)}%` : "—"}</td>
                  <td className="px-4 py-2 text-right">{p.kpis?.casa_ratio !== null ? `${(p.kpis.casa_ratio * 100).toFixed(1)}%` : "—"}</td>
                  <td className="px-4 py-2 text-right">{p.kpis?.npl_ratio !== null ? `${(p.kpis.npl_ratio * 100).toFixed(1)}%` : "—"}</td>
                  <td className="px-4 py-2 text-right text-green">{p.kpis?.roe !== null ? `${(p.kpis.roe * 100).toFixed(1)}%` : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      </div>
    </div>
  );
}
