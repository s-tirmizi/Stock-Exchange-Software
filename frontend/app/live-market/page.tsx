// Live Market -- MASTER PROMPT nav item. Sector-wide realtime ticker view
// plus a symbol-level order book / time & sales explorer.

import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import LiveMarketExplorer from "@/components/realtime/LiveMarketExplorer";
import { api } from "@/lib/api";
import type { BankConstituent } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function LiveMarketPage() {
  let banks: BankConstituent[] = [];
  try {
    banks = (await api.banks()) as BankConstituent[];
  } catch {
    banks = [];
  }

  return (
    <div>
      <RealtimeHeader title="Live Market" subtitle="Order book, time & sales for the Commercial Banks universe" />
      <div className="p-6">
        <Panel>
          <PanelHeader title="Symbol Explorer" />
          <LiveMarketExplorer banks={banks} />
        </Panel>
      </div>
    </div>
  );
}
