"use client";

// MASTER PROMPT #20: Bank Detail Tabs, all served off one canonical
// /bank/[symbol] page (MASTER PROMPT #19) so every entry point in the app
// lands on the same complete page.

import { useState } from "react";
import type { BankProfile } from "@/lib/types";
import OverviewTab from "./tabs/OverviewTab";
import TechnicalTab from "./tabs/TechnicalTab";
import FundamentalsTab from "./tabs/FundamentalsTab";
import KpiTab from "./tabs/KpiTab";
import ValuationTab from "./tabs/ValuationTab";
import RiskTab from "./tabs/RiskTab";
import DividendsTab from "./tabs/DividendsTab";
import AiResearchTab from "./tabs/AiResearchTab";
import HistoricalTab from "./tabs/HistoricalTab";
import RealtimeTab from "./tabs/RealtimeTab";
import BacktestTab from "./tabs/BacktestTab";
import NewsTab from "./tabs/NewsTab";

const TABS = [
  "Overview", "Realtime", "Technical", "Fundamentals", "Banking KPIs",
  "Valuation", "Risk", "Dividends", "News", "AI Research", "Historical", "Backtest",
];

export default function BankTabs({ symbol, profile }: { symbol: string; profile: BankProfile }) {
  const [active, setActive] = useState("Overview");

  return (
    <div>
      <div className="flex gap-1 overflow-x-auto border-b border-border-soft px-6">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setActive(t)}
            className={`shrink-0 border-b-2 px-3 py-3 text-[12.5px] font-medium ${
              active === t ? "border-cyan text-text" : "border-transparent text-text-dim hover:text-text"
            }`}
          >
            {t}
          </button>
        ))}
      </div>
      <div className="p-6">
        {active === "Overview" && <OverviewTab profile={profile} />}
        {active === "Realtime" && <RealtimeTab symbol={symbol} profile={profile} />}
        {active === "Technical" && <TechnicalTab symbol={symbol} profile={profile} />}
        {active === "Fundamentals" && <FundamentalsTab profile={profile} />}
        {active === "Banking KPIs" && <KpiTab profile={profile} />}
        {active === "Valuation" && <ValuationTab symbol={symbol} profile={profile} />}
        {active === "Risk" && <RiskTab profile={profile} />}
        {active === "Dividends" && <DividendsTab profile={profile} />}
        {active === "News" && <NewsTab symbol={symbol} />}
        {active === "AI Research" && <AiResearchTab symbol={symbol} />}
        {active === "Historical" && <HistoricalTab symbol={symbol} />}
        {active === "Backtest" && <BacktestTab symbol={symbol} />}
      </div>
    </div>
  );
}
