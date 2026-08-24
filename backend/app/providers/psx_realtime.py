"""
PSXRealtimeProvider -- adapter for an AUTHORIZED PSX real-time market-data
feed (e.g. a PSX Level 1 / Level 1+ data-vending product).

MASTER PROMPT #5 / #58: PSX Data Portal itself only serves delayed data,
and licensed redistribution of real-time PSX data requires a commercial
data-vending agreement with PSX (or an authorized redistributor). This
class is intentionally NOT wired to any scraper. It is the integration
point where a licensed feed SDK/socket/FIX connection would be dropped in
once credentials exist.

Until PSX_FEED_HOST / PSX_FEED_API_KEY (etc., see .env.example) are set,
`is_configured()` returns False and the application must fall back to
DemoProvider or PSXHistoricalProvider rather than instantiate this class
for live traffic -- see app/services/provider_factory.py.

Every method below either:
  (a) makes the authorized call once implemented, tagging the result
      DataStatus.LIVE / DataStatus.DELAYED depending on what the feed
      product actually grants, or
  (b) raises FeedNotConfiguredError / FeedUnavailableError, which the API
      layer turns into the "LIVE FEED UNAVAILABLE" state (MASTER PROMPT
      #50) -- it never returns a fabricated value.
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


class FeedNotConfiguredError(RuntimeError):
    """Raised when no PSX feed credentials are present in the environment."""


class FeedUnavailableError(RuntimeError):
    """Raised when the feed is configured but the connection/session failed."""


class PSXRealtimeProvider(MarketDataProvider):
    name = "psx_realtime"

    def __init__(self):
        self.host = os.getenv("PSX_FEED_HOST")
        self.port = os.getenv("PSX_FEED_PORT")
        self.api_key = os.getenv("PSX_FEED_API_KEY")
        self.api_secret = os.getenv("PSX_FEED_API_SECRET")
        self.feed_tier = os.getenv("PSX_FEED_TIER", "LEVEL1")  # LEVEL1 | LEVEL1_PLUS
        self._connected = False

    def is_configured(self) -> bool:
        return bool(self.host and self.api_key)

    def _require_configured(self):
        if not self.is_configured():
            raise FeedNotConfiguredError(
                "PSX real-time feed is not configured. Set PSX_FEED_HOST, "
                "PSX_FEED_API_KEY (and PSX_FEED_API_SECRET if required) in "
                ".env, obtained through an authorized PSX data-vending "
                "agreement. Falling back to DemoProvider/PSXHistoricalProvider."
            )

    def connect(self):
        """Establish the authorized session with the feed vendor.

        Intentionally left as an integration stub: the concrete transport
        (FIX, proprietary TCP/WebSocket SDK, vendor REST gateway, etc.)
        depends entirely on which PSX-authorized data vendor is contracted.
        """
        self._require_configured()
        raise FeedUnavailableError(
            "PSXRealtimeProvider.connect() is not implemented against a "
            "specific vendor transport yet. Implement this method against "
            "your authorized PSX Level 1/1+ feed SDK, then this provider "
            "becomes active automatically via provider_factory."
        )

    # ---- MarketDataProvider contract -------------------------------------------------
    def get_bank_universe(self) -> list[BankConstituent]:
        self._require_configured()
        raise FeedUnavailableError("Live constituent metadata not yet wired to a feed vendor.")

    def get_quote(self, symbol: str) -> Quote:
        self._require_configured()
        raise FeedUnavailableError(f"No live connection for {symbol}.")

    def get_quotes(self, symbols: list[str]) -> list[Quote]:
        self._require_configured()
        raise FeedUnavailableError("No live connection.")

    def get_order_book(self, symbol: str) -> OrderBook:
        self._require_configured()
        if self.feed_tier != "LEVEL1_PLUS":
            return OrderBook(
                symbol=symbol, status=DataStatus.UNAVAILABLE, as_of=datetime.now(timezone.utc),
                source=self.name, available=False,
                unavailable_reason="Order-book data unavailable for current feed.",
            )
        raise FeedUnavailableError("No live connection.")

    def get_trades(self, symbol: str, limit: int = 50) -> list[Trade]:
        self._require_configured()
        raise FeedUnavailableError("No live connection.")

    def get_history(self, symbol: str, period: str = "1Y") -> PriceHistoryResult:
        # Historical bars are typically served by PSXHistoricalProvider even
        # when PSXRealtimeProvider is active; kept here for interface parity.
        self._require_configured()
        raise FeedUnavailableError("Use PSXHistoricalProvider for bar history.")

    def get_market_status(self) -> MarketStatus:
        if not self.is_configured():
            return MarketStatus(
                session_state=MarketSessionState.UNKNOWN, status=DataStatus.UNAVAILABLE,
                as_of=datetime.now(timezone.utc), source=self.name, connection_ok=False,
            )
        raise FeedUnavailableError("No live connection.")

    def get_fundamentals(self, symbol: str) -> Fundamentals:
        raise FeedUnavailableError("Fundamentals are served by PSXHistoricalProvider / disclosure ingestion, not the real-time tick feed.")

    def get_announcements(self, symbol: Optional[str] = None, limit: int = 50) -> list[Announcement]:
        raise FeedUnavailableError("Announcement ingestion not yet wired.")

    def subscribe(self, symbols: list[str]):
        self._require_configured()
        raise FeedUnavailableError("Streaming subscription not yet implemented.")

    def unsubscribe(self, symbols: list[str]):
        self._require_configured()
        raise FeedUnavailableError("Streaming subscription not yet implemented.")
