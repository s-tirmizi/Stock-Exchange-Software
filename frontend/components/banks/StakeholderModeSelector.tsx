"use client";

// MASTER PROMPT #26-31: changes information PRIORITY, not underlying data.
// This scaffold implements it as a client-side preference that reorders
// which BankTabs opens first; the data itself is identical in every mode.

const MODES: Record<string, string> = {
  investor: "Investor",
  research: "Equity Research Analyst",
  management: "Bank Management",
  risk: "Risk Analyst",
  regulatory: "Regulatory / Compliance",
  executive: "Executive Overview",
};

export default function StakeholderModeSelector({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="rounded border border-border-soft bg-panel-2 px-3 py-1.5 text-[12px] text-text-dim"
    >
      {Object.entries(MODES).map(([k, label]) => (
        <option key={k} value={k}>
          {label} view
        </option>
      ))}
    </select>
  );
}
