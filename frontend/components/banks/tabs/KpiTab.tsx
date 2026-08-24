import StatCard from "@/components/ui/StatCard";
import { fmtRatioPct } from "@/lib/format";
import type { BankProfile } from "@/lib/types";

// MASTER PROMPT #23: banking KPIs -- NIM, CASA, NPL, coverage, etc.
export default function KpiTab({ profile }: { profile: BankProfile }) {
  const k = profile.kpis;
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      <StatCard label="NIM" value={fmtRatioPct(k.nim)} />
      <StatCard label="CASA Ratio" value={fmtRatioPct(k.casa_ratio)} />
      <StatCard label="Deposit Growth" value={fmtRatioPct(k.deposit_growth)} />
      <StatCard label="Advances Growth" value={fmtRatioPct(k.advances_growth)} />
      <StatCard label="Advances / Deposits" value={fmtRatioPct(k.advances_to_deposits)} />
      <StatCard label="NPL Ratio" value={fmtRatioPct(k.npl_ratio)} accentClass={k.npl_ratio && k.npl_ratio > 0.08 ? "text-red" : undefined} />
      <StatCard label="NPL Coverage Ratio" value={fmtRatioPct(k.npl_coverage_ratio)} />
      <StatCard label="Cost-to-Income" value={fmtRatioPct(k.cost_to_income)} />
      <StatCard label="ROE" value={fmtRatioPct(k.roe)} accentClass="text-green" />
      <StatCard label="ROA" value={fmtRatioPct(k.roa)} />
      <StatCard label="Liquid Assets Ratio" value={fmtRatioPct(k.liquid_assets_ratio)} />
      <StatCard label="Capital Adequacy Ratio" value={fmtRatioPct(k.capital_adequacy_ratio)} />
    </div>
  );
}
