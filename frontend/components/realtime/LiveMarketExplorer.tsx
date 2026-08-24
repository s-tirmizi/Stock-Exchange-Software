"use client";

// MASTER PROMPT #16/#17: order book + time & sales for whichever symbol is
// selected. Honestly reports "Order-book data unavailable for current feed"
// rather than fabricating levels.

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { fmtNumber, fmtPrice } from "@/lib/format";
import DataStatusBadge from "@/components/ui/DataStatusBadge";
import type { BankConstituent, OrderBook } from "@/lib/types";

export default function LiveMarketExplorer({ banks }: { banks: BankConstituent[] }) {
  const [symbol, setSymbol] = useState(banks[0]?.symbol || "HBL");
  const [book, setBook] = useState<OrderBook | null>(null);
  const [trades, setTrades] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!symbol) return;
    setLoading(true);
    Promise.all([api.orderBook(symbol).catch(() => null), api.trades(symbol).catch(() => [])])
      .then(([b, t]) => {
        setBook(b as OrderBook | null);
        setTrades((t as any[]) || []);
      })
      .finally(() => setLoading(false));
  }, [symbol]);

  return (
    <div>
      <div className="flex flex-wrap gap-2 border-b border-border-soft p-4">
        {banks.map((b) => (
          <button
            key={b.symbol}
            onClick={() => setSymbol(b.symbol)}
            className={`rounded px-3 py-1.5 font-mono-data text-[12px] ${
              symbol === b.symbol ? "bg-cyan/15 text-cyan" : "bg-panel-2 text-text-dim hover:text-text"
            }`}
          >
            {b.symbol}
          </button>
        ))}
      </div>

      <div className="grid gap-6 p-4 lg:grid-cols-2">
        <div>
          <div className="mb-2 flex items-center justify-between">
            <h4 className="font-display text-sm font-semibold">Order Book</h4>
            {book && <DataStatusBadge status={book.status} />}
          </div>
          {loading ? (
            <div className="text-text-faint text-[12.5px]">Loading…</div>
          ) : book && book.available ? (
            <div>
              <div className="mb-2 flex justify-between text-[11.5px] text-text-dim">
                <span>Spread: {book.bids[0] && book.asks[0] ? (book.asks[0].price - book.bids[0].price).toFixed(2) : "—"}</span>
                <span>Best Bid: {fmtPrice(book.bids[0]?.price)}</span>
                <span>Best Ask: {fmtPrice(book.asks[0]?.price)}</span>
              </div>
              <table className="w-full font-mono-data text-[12px]">
                <thead className="text-text-faint">
                  <tr>
                    <th className="pb-1 text-left">Bid Size</th>
                    <th className="pb-1 text-left">Bid Price</th>
                    <th className="pb-1 text-right">Ask Price</th>
                    <th className="pb-1 text-right">Ask Size</th>
                  </tr>
                </thead>
                <tbody>
                  {book.bids.map((bid, i) => (
                    <tr key={i} className="border-t border-border-soft">
                      <td className="py-1 text-green">{fmtNumber(bid.size)}</td>
                      <td className="py-1 text-green">{bid.price.toFixed(2)}</td>
                      <td className="py-1 text-right text-red">{book.asks[i]?.price.toFixed(2) ?? "—"}</td>
                      <td className="py-1 text-right text-red">{fmtNumber(book.asks[i]?.size)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="rounded border border-border-soft bg-panel-2 p-4 text-[12.5px] text-text-faint">
              Order-book data unavailable for current feed.
            </div>
          )}
        </div>

        <div>
          <h4 className="mb-2 font-display text-sm font-semibold">Time & Sales</h4>
          <div className="max-h-80 overflow-y-auto">
            <table className="w-full font-mono-data text-[12px]">
              <thead className="sticky top-0 bg-panel text-text-faint">
                <tr>
                  <th className="pb-1 text-left">Time</th>
                  <th className="pb-1 text-right">Price</th>
                  <th className="pb-1 text-right">Qty</th>
                  <th className="pb-1 text-right">Side</th>
                </tr>
              </thead>
              <tbody>
                {trades.map((t, i) => (
                  <tr key={i} className="border-t border-border-soft">
                    <td className="py-1 text-text-dim">{new Date(t.timestamp).toLocaleTimeString()}</td>
                    <td className="py-1 text-right">{t.price?.toFixed(2)}</td>
                    <td className="py-1 text-right">{fmtNumber(t.quantity)}</td>
                    <td className={`py-1 text-right ${t.side === "BUY" ? "text-green" : "text-red"}`}>{t.side ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
