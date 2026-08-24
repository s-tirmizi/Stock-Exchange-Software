"use client";

import dynamic from "next/dynamic";
import type { RankingRow } from "@/lib/types";

// Loaded client-side only -- react-three-fiber/three.js touch the DOM/WebGL
// and must never execute during Next.js server rendering.
const BankingGalaxy = dynamic(() => import("./BankingGalaxy"), {
  ssr: false,
  loading: () => <div className="p-4 text-[12.5px] text-text-faint">Loading 3D sector view…</div>,
});

export default function BankingGalaxyClient({ rows }: { rows: RankingRow[] }) {
  return <BankingGalaxy rows={rows} />;
}
