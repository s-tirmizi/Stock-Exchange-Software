import StatCard from "@/components/ui/StatCard";
import DataStatusBadge from "@/components/ui/DataStatusBadge";
import { fmtNumber } from "@/lib/format";
import type { BankProfile } from "@/lib/types";

// MASTER PROMPT #23: banking-specific fundamentals, not generic
// industrial-company formulas.
export default function FundamentalsTab({ profile }: { profile: BankProfile }) {
  const f = profile.fundamentals;
  if (!f) return <div className="text-text-faint">Data unavailable.</div>;

  return (
    <div>
      <div className="mb-4 flex items-center gap-3">
        <span className="text-[12.5px] text-text-dim">Period: {f.period ?? "—"}</span>
        <DataStatusBadge status={f.status} />
      </div>
      <div className="mb-6">
        <h4 className="mb-2 font-display text-sm font-semibold text-text-dim">Earnings</h4>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <StatCard label="Net Interest Income" value={fmtNumber(f.net_interest_income)} />
          <StatCard label="Non-Interest Income" value={fmtNumber(f.non_interest_income)} />
          <StatCard label="Profit Before Tax" value={fmtNumber(f.profit_before_tax)} />
          <StatCard label="Profit After Tax" value={fmtNumber(f.profit_after_tax)} />
          <StatCard label="EPS" value={f.eps?.toFixed(2) ?? "—"} />
          <StatCard label="EPS (Prior Period)" value={f.eps_prior_period?.toFixed(2) ?? "—"} />
        </div>
      </div>
      <div>
        <h4 className="mb-2 font-display text-sm font-semibold text-text-dim">Balance Sheet</h4>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <StatCard label="Total Deposits" value={fmtNumber(f.total_deposits)} />
          <StatCard label="CASA Deposits" value={fmtNumber(f.casa_deposits)} />
          <StatCard label="Total Advances" value={fmtNumber(f.total_advances)} />
          <StatCard label="NPLs" value={fmtNumber(f.npls)} />
          <StatCard label="Total Assets" value={fmtNumber(f.total_assets)} />
          <StatCard label="Total Equity" value={fmtNumber(f.total_equity)} />
          <StatCard label="Capital Adequacy Ratio" value={f.capital_adequacy_ratio ? `${(f.capital_adequacy_ratio * 100).toFixed(1)}%` : "—"} />
        </div>
      </div>
    </div>
  );
}
