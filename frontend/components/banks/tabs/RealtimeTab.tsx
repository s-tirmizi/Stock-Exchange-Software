"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import DataStatusBadge from "@/components/ui/DataStatusBadge";
import { Panel, PanelHeader } from "@/components/ui/Panel";
import { fmtNumber, fmtPrice } from "@/lib/format";
import type { BankProfile, OrderBook } from "@/lib/types";

export default function RealtimeTab({ symbol, profile }: { symbol: string; profile: BankProfile }) {
  const [book, setBook] = useState<OrderBook | null>(null);

  useEffect(() => {
    api.orderBook(symbol).then((b) => setBook(b as OrderBook)).catch(() => setBook(null));
  }, [symbol]);

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Panel>
        <PanelHeader title="Intraday Realtime" right={<DataStatusBadge status={profile.data_status} />} />
        <div className="grid grid-cols-2 gap-4 p-4 text-[12.5px]">
          <div>
            <div className="text-text-faint">Price</div>
            <div className="font-mono-data text-lg">{fmtPrice(profile.quote.price)}</div>
          </div>
          <div>
            <div className="text-text-faint">Volume</div>
            <div className="font-mono-data text-lg">{fmtNumber(profile.quote.volume)}</div>
          </div>
          <div>
            <div className="text-text-faint">As of</div>
            <div className="font-mono-data">{profile.quote.as_of ? new Date(profile.quote.as_of).toLocaleTimeString() : "—"}</div>
          </div>
          <div>
            <div className="text-text-faint">Source</div>
            <div className="font-mono-data text-[11px]">{profile.quote.source}</div>
          </div>
        </div>
      </Panel>

      <Panel>
        <PanelHeader title="Order Book" right={book && <DataStatusBadge status={book.status} />} />
        {book && book.available ? (
          <table className="w-full p-4 font-mono-data text-[12px]">
            <thead className="text-text-faint">
              <tr>
                <th className="px-4 pb-1 text-left">Bid Size</th>
                <th className="pb-1 text-left">Bid</th>
                <th className="pb-1 text-right">Ask</th>
                <th className="px-4 pb-1 text-right">Ask Size</th>
              </tr>
            </thead>
            <tbody>
              {book.bids.map((bid, i) => (
                <tr key={i} className="border-t border-border-soft">
                  <td className="px-4 py-1 text-green">{fmtNumber(bid.size)}</td>
                  <td className="py-1 text-green">{bid.price.toFixed(2)}</td>
                  <td className="py-1 text-right text-red">{book.asks[i]?.price.toFixed(2) ?? "—"}</td>
                  <td className="px-4 py-1 text-right text-red">{fmtNumber(book.asks[i]?.size)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="p-4 text-[12.5px] text-text-faint">Order-book data unavailable for current feed.</div>
        )}
      </Panel>
    </div>
  );
}
