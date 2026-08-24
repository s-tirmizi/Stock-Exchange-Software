"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";

// MASTER PROMPT #10: Commercial-Banks-only navigation. No Global Markets,
// US Stocks, International Stocks, Crypto, or Forex entries.
const NAV = [
  { href: "/", label: "Dashboard" },
  { href: "/live-market", label: "Live Market" },
  { href: "/banks", label: "Banks" },
  { href: "/ranking", label: "Bank Ranking" },
  { href: "/screener", label: "Bank Screener" },
  { href: "/compare", label: "Compare Banks" },
  { href: "/watchlist", label: "Watchlist" },
  { href: "/fundamentals", label: "Bank Fundamentals" },
  { href: "/risk", label: "Bank Risk" },
  { href: "/research", label: "AI Research" },
  { href: "/backtesting", label: "Backtesting" },
  { href: "/settings", label: "Settings" },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="sticky top-0 hidden h-screen w-[232px] shrink-0 flex-col border-r border-border-soft bg-gradient-to-b from-panel/90 to-bg/90 md:flex">
      <div className="flex items-center gap-2.5 border-b border-border-soft px-[18px] py-[14px]">
        <div className="flex h-[34px] w-[34px] shrink-0 items-center justify-center rounded-[9px] bg-[conic-gradient(from_210deg,#49d3e8,#9c8dff,#34d999,#49d3e8)] shadow-[0_0_18px_rgba(73,211,232,0.35)]">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
            <path d="M3 21h18M5 21V9l7-5 7 5v12M9 21v-6h6v6" stroke="#00232b" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
        <div className="flex flex-col leading-[1.15]">
          <b className="font-display text-[14.5px] tracking-wide">PSX NOVA</b>
          <span className="text-[10.5px] uppercase tracking-wider text-text-faint">Commercial Banks</span>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto p-2.5">
        {NAV.map((item) => {
          const active = pathname === item.href || (item.href !== "/" && pathname?.startsWith(item.href));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={clsx(
                "relative mb-0.5 flex items-center gap-2.5 rounded-lg border border-transparent px-2.5 py-2 text-[13.2px] font-medium text-text-dim hover:bg-panel-2 hover:text-text",
                active && "border-cyan/20 bg-gradient-to-r from-cyan/10 to-transparent text-text"
              )}
            >
              {active && <span className="absolute -left-2.5 top-2 bottom-2 w-[3px] rounded bg-cyan shadow-[0_0_8px_#49d3e8]" />}
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-border-soft p-3">
        <div className="flex items-center gap-2 rounded-[9px] border border-border-soft bg-panel-2 px-2.5 py-2 text-[11.5px] text-text-dim">
          <span className="status-dot bg-green shadow-[0_0_7px_#34d999]" />
          PSX Commercial Banks
        </div>
      </div>
    </aside>
  );
}
