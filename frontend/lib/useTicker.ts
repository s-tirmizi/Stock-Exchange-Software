"use client";

// WebSocket hook for the persistent realtime ticker (MASTER PROMPT #12).
// Connects once to /ws/ticker and keeps the latest broadcast in state; the
// browser never polls PSX itself -- all updates arrive over this socket.

import { useEffect, useRef, useState } from "react";
import type { DataStatus, Quote } from "./types";

const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE || "ws://localhost:8000";

export interface TickerState {
  quotes: Quote[];
  dataStatus: DataStatus | "LIVE" | "UNKNOWN";
  connected: boolean;
  feedUnavailable: boolean;
  lastUpdate: string | null;
}

export function useTicker(): TickerState {
  const [state, setState] = useState<TickerState>({
    quotes: [],
    dataStatus: "UNKNOWN",
    connected: false,
    feedUnavailable: false,
    lastUpdate: null,
  });
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    let cancelled = false;
    let retryTimer: ReturnType<typeof setTimeout>;

    function connect() {
      if (cancelled) return;
      const ws = new WebSocket(`${WS_BASE}/ws/ticker`);
      wsRef.current = ws;

      ws.onopen = () => setState((s) => ({ ...s, connected: true }));
      ws.onclose = () => {
        setState((s) => ({ ...s, connected: false }));
        retryTimer = setTimeout(connect, 3000);
      };
      ws.onerror = () => ws.close();
      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data);
          if (msg.type === "ticker_update") {
            setState((s) => ({
              ...s,
              quotes: msg.quotes,
              dataStatus: msg.data_status,
              feedUnavailable: false,
              lastUpdate: new Date().toISOString(),
            }));
          } else if (msg.type === "feed_unavailable") {
            setState((s) => ({ ...s, feedUnavailable: true }));
          }
        } catch {
          // ignore malformed frame
        }
      };
    }

    connect();
    return () => {
      cancelled = true;
      clearTimeout(retryTimer);
      wsRef.current?.close();
    };
  }, []);

  return state;
}
