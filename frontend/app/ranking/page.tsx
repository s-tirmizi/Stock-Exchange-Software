import RankingTable from "@/components/banks/RankingTable";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { api } from "@/lib/api";
import type { RankingRow } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function RankingPage() {
  let rows: RankingRow[] = [];
  try {
    rows = (await api.ranking()) as RankingRow[];
  } catch {
    rows = [];
  }
  return (
    <div>
      <RealtimeHeader title="Bank Ranking" subtitle="Sortable, filterable, searchable — click any row for the full bank page" />
      <div className="p-6">
        <RankingTable rows={rows} />
      </div>
    </div>
  );
}
