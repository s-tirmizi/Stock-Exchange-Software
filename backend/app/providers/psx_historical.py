"""
PSXHistoricalProvider -- adapter for authorized end-of-day / historical PSX
data and verified financial-statement data (fundamentals, disclosures).

Distinct from PSXRealtimeProvider because historical/EOD data and audited
financial statements are typically licensed and ingested differently than
a tick-level real-time feed (batch files, a PSX Data Portal EOD product,
XBRL/PDF filings, or a financial-data vendor). This class is the seam for
that ingestion pipeline; until configured it raises rather than fabricates
data (MASTER PROMPT #57).
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Optional

from app.providers.base import (
    Announcement,
    BankConstituent,
    DataStatus,
    Fundamentals,
    MarketDataProvider,
    MarketSessionState,
    MarketStatus,
    OrderBook,
    PriceHistoryResult,
    Quote,
    Trade,
)


class HistoricalSourceNotConfiguredError(RuntimeError):
    pass


class PSXHistoricalProvider(MarketDataProvider):
    name = "psx_historical"

    def __init__(self):
        self.eod_source_path = os.getenv("PSX_EOD_DATA_PATH")  # e.g. ingested batch files / DB
        self.disclosures_source = os.getenv("PSX_DISCLOSURES_SOURCE")  # verified filings feed

    def is_configured(self) -> bool:
        return bool(self.eod_source_path)

    def _require_configured(self):
        if not self.is_configured():
            raise HistoricalSourceNotConfiguredError(
                "No authorized historical/EOD data source configured. Set "
                "PSX_EOD_DATA_PATH (and PSX_DISCLOSURES_SOURCE for verified "
                "financial statements) in .env."
            )

    def get_bank_universe(self) -> list[BankConstituent]:
        self._require_configured()
        raise NotImplementedError("Wire this to your authorized index-constituent metadata source.")

    def get_quote(self, symbol: str) -> Quote:
        raise NotImplementedError("PSXHistoricalProvider does not serve live quotes; use PSXRealtimeProvider or the last EOD close via get_history().")

    def get_quotes(self, symbols: list[str]) -> list[Quote]:
        raise NotImplementedError

    def get_order_book(self, symbol: str) -> OrderBook:
        return OrderBook(symbol=symbol, status=DataStatus.UNAVAILABLE, as_of=datetime.now(timezone.utc),
                          source=self.name, available=False, unavailable_reason="Order-book data unavailable for current feed.")

    def get_trades(self, symbol: str, limit: int = 50) -> list[Trade]:
        return []

    def get_history(self, symbol: str, period: str = "1Y") -> PriceHistoryResult:
        self._require_configured()
        raise NotImplementedError("Implement EOD bar ingestion from your licensed historical data source.")

    def get_market_status(self) -> MarketStatus:
        return MarketStatus(session_state=MarketSessionState.UNKNOWN, status=DataStatus.HISTORICAL,
                             as_of=datetime.now(timezone.utc), source=self.name, connection_ok=self.is_configured())

    def get_fundamentals(self, symbol: str) -> Fundamentals:
        self._require_configured()
        raise NotImplementedError("Implement ingestion of verified financial statements (annual/quarterly reports, PSX filings).")

    def get_announcements(self, symbol: Optional[str] = None, limit: int = 50) -> list[Announcement]:
        self._require_configured()
        raise NotImplementedError("Implement ingestion of PSX/regulatory announcement feed.")
