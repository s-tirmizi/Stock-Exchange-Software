"use client";

// MASTER PROMPT #49: DemoProvider must be prominently labeled and never
// silently mistaken for production data.

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { SystemStatus } from "@/lib/types";

export default function DemoBanner() {
  const [status, setStatus] = useState<SystemStatus | null>(null);

  useEffect(() => {
    api
      .systemStatus()
      .then((s) => setStatus(s as SystemStatus))
      .catch(() => setStatus(null));
  }, []);

  if (!status?.demo_fallback) return null;

  return (
    <div className="border-b border-amber/30 bg-amber/10 px-6 py-2 text-center text-[11.5px] font-medium text-amber">
      DEMO DATA — this instance is running on synthetic data (DemoProvider). No authorized PSX real-time feed is
      configured. See README for connecting a licensed feed.
    </div>
  );
}
