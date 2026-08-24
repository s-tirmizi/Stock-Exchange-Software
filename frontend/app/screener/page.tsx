"use client";

// MASTER PROMPT #40: Bank Screener. Presets are saved to localStorage
// client-side (no login/user system in this scaffold).

import { useEffect, useState } from "react";
import Link from "next/link";
import RealtimeHeader from "@/components/realtime/RealtimeHeader";
import { Panel } from "@/components/ui/Panel";
import { api } from "@/lib/api";
import { fmtPrice } from "@/lib/format";

interface Preset {
  name: string;
  params: Record<string, string>;
}

export default function ScreenerPage() {
  const [roeMin, setRoeMin] = useState("");
  const [pbMax, setPbMax] = useState("");
  const [peMax, setPeMax] = useState("");
  const [nplMax, setNplMax] = useState("");
  const [scoreMin, setScoreMin] = useState("");
  const [results, setResults] = useState<any[]>([]);
  const [presets, setPresets] = useState<Preset[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    try {
      const stored = localStorage.getItem("psx-nova-screener-presets");
      if (stored) setPresets(JSON.parse(stored));
    } catch {
      /* ignore */
    }
  }, []);

  const buildParams = () => {
    const p: Record<string, string> = {};
    if (roeMin) p.roe_min = roeMin;
    if (pbMax) p.pb_max = pbMax;
    if (peMax) p.pe_max = peMax;
    if (nplMax) p.npl_max = nplMax;
    if (scoreMin) p.overall_score_min = scoreMin;
    return p;
  };

  const run = async () => {
    setLoading(true);
    try {
      const r = await api.screener(buildParams());
      setResults(r as any[]);
    } finally {
      setLoading(false);
    }
  };

  const savePreset = () => {
    const name = prompt("Preset name?");
    if (!name) return;
    const next = [...presets, { name, params: buildParams() }];
    setPresets(next);
    localStorage.setItem("psx-nova-screener-presets", JSON.stringify(next));
  };

  return (
    <div>
      <RealtimeHeader title="Bank Screener" subtitle="ROE, P/B, NPL, Overall Score and more" />
      <div className="p-6">
        <Panel className="mb-6 p-4">
          <div className="flex flex-wrap items-end gap-3">
            <Field label="ROE >" value={roeMin} onChange={setRoeMin} placeholder="0.15" />
            <Field label="P/B <" value={pbMax} onChange={setPbMax} placeholder="1.5" />
            <Field label="P/E <" value={peMax} onChange={setPeMax} placeholder="10" />
            <Field label="NPL <" value={nplMax} onChange={setNplMax} placeholder="0.06" />
            <Field label="Overall Score >" value={scoreMin} onChange={setScoreMin} placeholder="75" />
            <button onClick={run} disabled={loading} className="rounded bg-cyan/15 px-4 py-1.5 text-[12.5px] font-medium text-cyan hover:bg-cyan/25">
              {loading ? "Screening…" : "Run Screener"}
            </button>
            <button onClick={savePreset} className="rounded bg-panel-2 px-4 py-1.5 text-[12.5px] text-text-dim hover:text-text">
              Save Preset
            </button>
          </div>
          {presets.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-2 border-t border-border-soft pt-3">
              {presets.map((p) => (
                <button
                  key={p.name}
                  onClick={() => {
                    setRoeMin(p.params.roe_min || "");
                    setPbMax(p.params.pb_max || "");
                    setPeMax(p.params.pe_max || "");
                    setNplMax(p.params.npl_max || "");
                    setScoreMin(p.params.overall_score_min || "");
                  }}
                  className="rounded bg-panel-2 px-2.5 py-1 text-[11px] text-text-dim hover:text-text"
                >
                  {p.name}
                </button>
              ))}
            </div>
          )}
        </Panel>

        <Panel>
          <table className="w-full font-mono-data text-[12px]">
            <thead>
              <tr className="text-[10.5px] uppercase tracking-wide text-text-faint">
                <th className="px-4 py-2 text-left">Symbol</th>
                <th className="px-4 py-2 text-left">Bank</th>
                <th className="px-4 py-2 text-right">Price</th>
                <th className="px-4 py-2 text-right">ROE</th>
                <th className="px-4 py-2 text-right">P/B</th>
                <th className="px-4 py-2 text-right">P/E</th>
                <th className="px-4 py-2 text-right">NPL</th>
                <th className="px-4 py-2 text-right">Score</th>
              </tr>
            </thead>
            <tbody>
              {results.map((r) => (
                <tr key={r.symbol} className="border-t border-border-soft hover:bg-panel-2">
                  <td className="px-4 py-2 font-semibold">
                    <Link href={`/bank/${r.symbol}`} className="hover:text-cyan">
                      {r.symbol}
                    </Link>
                  </td>
                  <td className="px-4 py-2 text-text-dim">{r.bank}</td>
                  <td className="px-4 py-2 text-right">{fmtPrice(r.price)}</td>
                  <td className="px-4 py-2 text-right">{r.roe !== null ? `${(r.roe * 100).toFixed(1)}%` : "—"}</td>
                  <td className="px-4 py-2 text-right">{r.pb?.toFixed(2) ?? "—"}</td>
                  <td className="px-4 py-2 text-right">{r.pe?.toFixed(2) ?? "—"}</td>
                  <td className="px-4 py-2 text-right">{r.npl_ratio !== null ? `${(r.npl_ratio * 100).toFixed(1)}%` : "—"}</td>
                  <td className="px-4 py-2 text-right text-cyan">{r.overall_score ?? "—"}</td>
                </tr>
              ))}
              {results.length === 0 && (
                <tr>
                  <td colSpan={8} className="px-4 py-6 text-center text-text-faint">
                    Run the screener to see matching banks.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </Panel>
      </div>
    </div>
  );
}

function Field({ label, value, onChange, placeholder }: { label: string; value: string; onChange: (v: string) => void; placeholder: string }) {
  return (
    <label className="flex flex-col gap-1 text-[11px] text-text-faint">
      {label}
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-24 rounded border border-border-soft bg-panel-2 px-2 py-1.5 font-mono-data text-[12px] outline-none focus:border-cyan/40"
      />
    </label>
  );
}
