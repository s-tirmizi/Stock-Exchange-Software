"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Panel } from "@/components/ui/Panel";
import DataStatusBadge from "@/components/ui/DataStatusBadge";

export default function NewsTab({ symbol }: { symbol: string }) {
  const [items, setItems] = useState<any[]>([]);

  useEffect(() => {
    api.news(symbol).then((r) => setItems(r as any[])).catch(() => setItems([]));
  }, [symbol]);

  return (
    <div className="space-y-3">
      {items.length === 0 && <div className="text-text-faint">Data unavailable.</div>}
      {items.map((n, i) => (
        <Panel key={i} className="p-4">
          <div className="mb-1 flex items-center justify-between">
            <span className="rounded bg-panel-2 px-2 py-0.5 text-[10.5px] uppercase tracking-wide text-text-dim">{n.category}</span>
            <DataStatusBadge status={n.status} />
          </div>
          <div className="font-medium">{n.headline}</div>
          <div className="mt-1 text-[11px] text-text-faint">
            {n.source} · {new Date(n.date).toLocaleString()}
          </div>
        </Panel>
      ))}
    </div>
  );
}
