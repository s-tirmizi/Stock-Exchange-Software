"""
MarketDataProvider abstraction.

Every source of market/fundamental data in PSX NOVA -- live, historical, or
demo -- implements this interface. Application code (API routes, WebSocket
manager, analytics engine) NEVER talks to a concrete provider directly; it
only depends on this contract. That is what lets an authorized PSX
real-time feed be dropped in later purely through environment configuration
(see PSXRealtimeProvider) without touching a single line of API/route code.

Design rules baked into this module (see MASTER PROMPT #49, #57, #58):
  * A provider either returns real data with a real DataStatus, or it
    raises / returns None. It must NEVER silently fabricate a value to
    fill a gap.
  * Every payload the provider returns carries a `status` (DataStatus) and
    an `as_of` timestamp so the UI can render LIVE / DELAYED / HISTORICAL /
    DEMO honestly (see MASTER PROMPT #6, #46).
"""

from __future__ import annotations

import abc
import enum
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


class DataStatus(str, enum.Enum):
    """Honest labeling of where a piece of data actually came from."""

    LIVE = "LIVE"
    DELAYED = "DELAYED"
    HISTORICAL = "HISTORICAL"
    DEMO = "DEMO"
    UNAVAILABLE = "UNAVAILABLE"


class MarketSessionState(str, enum.Enum):
    """PSX session state used for the executive dashboard status pill.

    This only models the values the app renders; it does not hardcode a
    holiday/trading-hours calendar -- that decision belongs to whichever
    provider is answering get_market_status().
    """

    OPEN = "OPEN"
    CLOSED = "CLOSED"
    PRE_OPEN = "PRE_OPEN"
    HALTED = "HALTED"
    UNKNOWN = "UNKNOWN"


@dataclass
class Quote:
    symbol: str
    price: Optional[float]
    change: Optional[float]
    change_pct: Optional[float]
    volume: Optional[int]
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    prev_close: Optional[float] = None
    market_cap: Optional[float] = None
    status: DataStatus = DataStatus.UNAVAILABLE
    as_of: Optional[datetime] = None
    source: str = "unknown"


@dataclass
class OrderBookLevel:
    price: float
    size: int


@dataclass
class OrderBook:
    symbol: str
    bids: list[OrderBookLevel] = field(default_factory=list)
    asks: list[OrderBookLevel] = field(default_factory=list)
    status: DataStatus = DataStatus.UNAVAILABLE
    as_of: Optional[datetime] = None
    source: str = "unknown"
    available: bool = False
    unavailable_reason: Optional[str] = None

    @property
    def best_bid(self) -> Optional[float]:
        return self.bids[0].price if self.bids else None

    @property
    def best_ask(self) -> Optional[float]:
        return self.asks[0].price if self.asks else None

    @property
    def spread(self) -> Optional[float]:
        if self.best_bid is None or self.best_ask is None:
            return None
        return round(self.best_ask - self.best_bid, 4)

    @property
    def bid_depth(self) -> int:
        return sum(level.size for level in self.bids)

    @property
    def ask_depth(self) -> int:
        return sum(level.size for level in self.asks)

    @property
    def imbalance(self) -> Optional[float]:
        total = self.bid_depth + self.ask_depth
        if total == 0:
            return None
        return round((self.bid_depth - self.ask_depth) / total, 4)


@dataclass
class Trade:
    symbol: str
    price: float
    quantity: int
    timestamp: datetime
    side: Optional[str] = None  # "BUY" | "SELL" | None if not reliably inferable
    status: DataStatus = DataStatus.UNAVAILABLE
    source: str = "unknown"


@dataclass
class MarketStatus:
    session_state: MarketSessionState
    status: DataStatus
    as_of: Optional[datetime]
    next_open: Optional[datetime] = None
    next_close: Optional[datetime] = None
    source: str = "unknown"
    connection_ok: bool = False
    last_successful_update: Optional[datetime] = None


@dataclass
class BankConstituent:
    """One member of the Commercial Banks universe, sourced from provider
    metadata at runtime rather than hardcoded app logic (MASTER PROMPT #9)."""

    symbol: str
    name: str
    sector: str = "Commercial Banks"
    listed: bool = True
    shares_outstanding: Optional[float] = None


@dataclass
class Fundamentals:
    symbol: str
    period: Optional[str] = None  # e.g. "FY2025", "Q2FY2026"
    as_of: Optional[datetime] = None
    status: DataStatus = DataStatus.UNAVAILABLE
    source: str = "unknown"
    # Earnings
    net_interest_income: Optional[float] = None
    non_interest_income: Optional[float] = None
    profit_before_tax: Optional[float] = None
    profit_after_tax: Optional[float] = None
    eps: Optional[float] = None
    eps_prior_period: Optional[float] = None
    # Balance sheet / banking KPIs
    total_deposits: Optional[float] = None
    total_deposits_prior: Optional[float] = None
    casa_deposits: Optional[float] = None
    total_advances: Optional[float] = None
    total_advances_prior: Optional[float] = None
    npls: Optional[float] = None
    npl_provisions: Optional[float] = None
    total_assets: Optional[float] = None
    total_equity: Optional[float] = None
    capital_adequacy_ratio: Optional[float] = None
    liquid_assets: Optional[float] = None
    operating_expenses: Optional[float] = None
    total_income: Optional[float] = None
    # Valuation inputs
    shares_outstanding: Optional[float] = None
    book_value_per_share: Optional[float] = None
    # Dividends
    dividend_per_share: Optional[float] = None
    dividend_history: list[dict] = field(default_factory=list)


@dataclass
class Announcement:
    symbol: str
    category: str
    headline: str
    date: datetime
    source: str
    link: Optional[str] = None
    status: DataStatus = DataStatus.UNAVAILABLE


class MarketDataProvider(abc.ABC):
    """Abstract contract every data source must satisfy.

    See MASTER PROMPT #5 (real-time provider interface) and #49 (provider
    abstraction / DemoProvider / PSXRealtimeProvider / PSXHistoricalProvider).
    """

    name: str = "abstract"

    @abc.abstractmethod
    def get_bank_universe(self) -> list[BankConstituent]:
        """Current Commercial Banks constituents, from provider metadata."""

    @abc.abstractmethod
    def get_quote(self, symbol: str) -> Quote:
        ...

    @abc.abstractmethod
    def get_quotes(self, symbols: list[str]) -> list[Quote]:
        ...

    @abc.abstractmethod
    def get_order_book(self, symbol: str) -> OrderBook:
        ...

    @abc.abstractmethod
    def get_trades(self, symbol: str, limit: int = 50) -> list[Trade]:
        ...

    @abc.abstractmethod
    def get_history(self, symbol: str, period: str = "1Y") -> "PriceHistoryResult":
        ...

    @abc.abstractmethod
    def get_market_status(self) -> MarketStatus:
        ...

    @abc.abstractmethod
    def get_fundamentals(self, symbol: str) -> Fundamentals:
        ...

    @abc.abstractmethod
    def get_announcements(self, symbol: Optional[str] = None, limit: int = 50) -> list[Announcement]:
        ...

    # --- streaming (real-time providers only; historical/demo may raise
    # NotImplementedError or provide a synthetic ticking substitute clearly
    # marked DataStatus.DEMO) ---
    def subscribe(self, symbols: list[str]):
        raise NotImplementedError

    def unsubscribe(self, symbols: list[str]):
        raise NotImplementedError


@dataclass
class PriceBar:
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


@dataclass
class PriceHistoryResult:
    symbol: str
    bars: list[PriceBar] = field(default_factory=list)
    status: DataStatus = DataStatus.UNAVAILABLE
    source: str = "unknown"
