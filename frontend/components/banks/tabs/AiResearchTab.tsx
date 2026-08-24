"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Panel, PanelHeader } from "@/components/ui/Panel";

// MASTER PROMPT #33/#35: narration grounded strictly in structured JSON;
// clearly labeled AI-generated; "Why this score?" style explanation lives
// on the Overview tab, this tab is the free-text narrative.
export default function AiResearchTab({ symbol }: { symbol: string }) {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api.aiResearch(symbol).then(setData).finally(() => setLoading(false));
  }, [symbol]);

  return (
    <Panel>
      <PanelHeader title="AI Research Note" right={<span className="text-[10.5px] uppercase tracking-wide text-amber">AI-generated</span>} />
      <div className="p-4">
        {loading && <div className="text-text-faint">Generating…</div>}
        {data && (
          <>
            <p className="text-[13px] leading-relaxed text-text-dim">{data.narrative}</p>
            <div className="mt-4 text-[10.5px] text-text-faint">Generator: {data.generator}</div>
            <p className="mt-3 text-[11px] text-text-faint">
              This narrative is generated only from verified, already-computed metrics for {symbol}. It is not a
              guaranteed prediction. Fields not present in the underlying data are reported as unavailable rather
              than invented.
            </p>
          </>
        )}
      </div>
    </Panel>
  );
}
