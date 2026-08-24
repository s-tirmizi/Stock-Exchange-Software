// Canonical bank detail page -- MASTER PROMPT #18/#19. Every entry point in
// the app (dashboard, ranking, screener, compare, watchlist, heatmap,
// ticker, search) routes here for a given symbol and renders the SAME
// complete page -- no partial pages exist anywhere else.

import { notFound } from "next/navigation";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import BankTabs from "@/components/banks/BankTabs";
import DataStatusBadge from "@/components/ui/DataStatusBadge";
import { api, ApiError } from "@/lib/api";
import type { BankProfile } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function BankDetailPage({ params }: { params: { symbol: string } }) {
  const symbol = params.symbol.toUpperCase();
  let profile: BankProfile | null = null;
  let feedError: string | null = null;

  try {
    profile = (await api.bank(symbol)) as BankProfile;
  } catch (e) {
    if (e instanceof ApiError && e.status === 404) notFound();
    feedError = (e as Error).message || "LIVE FEED UNAVAILABLE";
  }

  if (feedError) {
    return (
      <div>
        <RealtimeHeader title={symbol} subtitle="Commercial Banks" />
        <div className="p-6">
          <div className="rounded-lg border border-red/30 bg-red/10 p-6 text-red">
            LIVE FEED UNAVAILABLE
            <p className="mt-2 text-[12.5px] text-text-dim">{feedError}</p>
          </div>
        </div>
      </div>
    );
  }

  if (!profile) notFound();

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border-soft px-6 py-4">
        <div>
          <div className="text-[10.5px] uppercase tracking-wider text-text-faint">Commercial Banks</div>
          <h1 className="font-display text-2xl font-bold">{profile.symbol}</h1>
        </div>
        <DataStatusBadge status={profile.data_status} />
      </div>
      <BankTabs symbol={profile.symbol} profile={profile} />
    </div>
  );
}
