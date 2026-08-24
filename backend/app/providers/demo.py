"""
DemoProvider -- deterministic, clearly-labeled synthetic data generator.

MASTER PROMPT #49 / #57 / #58: this provider exists ONLY so the application
is runnable and demonstrable when authorized PSX feed credentials are not
configured. Every value it returns carries status=DataStatus.DEMO and the
frontend is required to render a "DEMO DATA" badge whenever it is the
active provider (see app/services/provider_factory.py). It must never be
mistaken for real PSX market data.

The synthetic data is internally consistent (a GBM-like random walk seeded
per symbol, banking ratios derived from a coherent balance sheet, and
fundamentals/earnings that move sensibly period over period) so downstream
analytics (technical indicators, scoring, ML, backtesting) exercise
realistically, but none of it should ever be presented as a real quote.
"""

from __future__ import annotations

import hashlib
import math
import random
from datetime import datetime, timedelta, timezone

from app.providers.base import (
    Announcement,
    BankConstituent,
    DataStatus,
    Fundamentals,
    MarketDataProvider,
    MarketSessionState,
    MarketStatus,
    OrderBook,
    OrderBookLevel,
    PriceBar,
    PriceHistoryResult,
    Quote,
    Trade,
)

# The current PSX Commercial Banks sector constituents, as would normally be
# read from provider/index metadata at runtime (MASTER PROMPT #9). Hardcoded
# here only as the DemoProvider's seed universe.
BANK_UNIVERSE: list[BankConstituent] = [
    BankConstituent("HBL", "Habib Bank Limited", shares_outstanding=1_466_000_000),
    BankConstituent("MEBL", "Meezan Bank Limited", shares_outstanding=1_959_000_000),
    BankConstituent("UBL", "United Bank Limited", shares_outstanding=1_224_000_000),
    BankConstituent("MCB", "MCB Bank Limited", shares_outstanding=1_185_000_000),
    BankConstituent("BAHL", "Bank AL Habib Limited", shares_outstanding=2_270_000_000),
    BankConstituent("NBP", "National Bank of Pakistan", shares_outstanding=2_127_000_000),
    BankConstituent("BOP", "The Bank of Punjab", shares_outstanding=2_517_000_000),
    BankConstituent("BAFL", "Bank Alfalah Limited", shares_outstanding=1_729_000_000),
]

_BASE_PRICE = {
    "HBL": 322.0, "MEBL": 401.0, "UBL": 305.0, "MCB": 289.0,
    "BAHL": 143.0, "NBP": 71.0, "BOP": 12.9, "BAFL": 78.0,
}


def _seeded_rng(symbol: str, salt: str = "") -> random.Random:
    h = hashlib.sha256(f"{symbol}:{salt}".encode()).hexdigest()
    return random.Random(int(h[:16], 16))


class DemoProvider(MarketDataProvider):
    name = "demo"

    def __init__(self):
        self._rng_session = random.Random(20260824)

    # ---------- universe ----------
    def get_bank_universe(self) -> list[BankConstituent]:
        return list(BANK_UNIVERSE)

    # ---------- quotes ----------
    def _synthetic_quote(self, symbol: str) -> Quote:
        base = _BASE_PRICE.get(symbol)
        if base is None:
            raise ValueError(f"Unknown demo symbol {symbol}")
        rng = _seeded_rng(symbol, datetime.now(timezone.utc).strftime("%Y-%m-%d-%H-%M"))
        drift = rng.uniform(-0.025, 0.025)
        price = round(base * (1 + drift), 2)
        change = round(price - base, 2)
        change_pct = round((change / base) * 100, 2)
        volume = int(rng.uniform(0.3, 3.5) * 1_000_000)
        constituent = next(c for c in BANK_UNIVERSE if c.symbol == symbol)
        market_cap = round(price * constituent.shares_outstanding, 0) if constituent.shares_outstanding else None
        return Quote(
            symbol=symbol,
            price=price,
            change=change,
            change_pct=change_pct,
            volume=volume,
            open=round(base * (1 + rng.uniform(-0.01, 0.01)), 2),
            high=round(price * (1 + abs(rng.uniform(0, 0.012))), 2),
            low=round(price * (1 - abs(rng.uniform(0, 0.012))), 2),
            prev_close=base,
            market_cap=market_cap,
            status=DataStatus.DEMO,
            as_of=datetime.now(timezone.utc),
            source="DemoProvider (synthetic, not real PSX data)",
        )

    def get_quote(self, symbol: str) -> Quote:
        return self._synthetic_quote(symbol)

    def get_quotes(self, symbols: list[str]) -> list[Quote]:
        return [self._synthetic_quote(s) for s in symbols]

    # ---------- order book (Level 1+ style) ----------
    def get_order_book(self, symbol: str) -> OrderBook:
        q = self._synthetic_quote(symbol)
        rng = _seeded_rng(symbol, "book" + datetime.now(timezone.utc).strftime("%Y-%m-%d-%H-%M"))
        tick = max(round(q.price * 0.0006, 2), 0.01)
        bids = [
            OrderBookLevel(price=round(q.price - tick * (i + 1), 2), size=int(rng.uniform(2_000, 45_000)))
            for i in range(5)
        ]
        asks = [
            OrderBookLevel(price=round(q.price + tick * (i + 1), 2), size=int(rng.uniform(2_000, 45_000)))
            for i in range(5)
        ]
        return OrderBook(
            symbol=symbol, bids=bids, asks=asks, status=DataStatus.DEMO,
            as_of=datetime.now(timezone.utc), source="DemoProvider (synthetic)", available=True,
        )

    # ---------- trades (time & sales) ----------
    def get_trades(self, symbol: str, limit: int = 50) -> list[Trade]:
        q = self._synthetic_quote(symbol)
        rng = _seeded_rng(symbol, "trades" + datetime.now(timezone.utc).strftime("%Y-%m-%d-%H-%M-%S"))
        now = datetime.now(timezone.utc)
        trades = []
        for i in range(limit):
            side = rng.choice(["BUY", "SELL"])
            px = round(q.price + rng.uniform(-0.4, 0.4), 2)
            trades.append(
                Trade(
                    symbol=symbol, price=px, quantity=int(rng.uniform(100, 8000)),
                    timestamp=now - timedelta(seconds=i * rng.uniform(1, 6)),
                    side=side, status=DataStatus.DEMO, source="DemoProvider (synthetic)",
                )
            )
        return trades

    # ---------- history ----------
    def get_history(self, symbol: str, period: str = "1Y") -> PriceHistoryResult:
        base = _BASE_PRICE.get(symbol)
        if base is None:
            raise ValueError(f"Unknown demo symbol {symbol}")
        days_map = {
            "1D": 1, "1W": 7, "1M": 22, "3M": 66, "6M": 132,
            "1Y": 260, "3Y": 780, "5Y": 1300, "MAX": 1800,
        }
        n = days_map.get(period, 260)
        rng = _seeded_rng(symbol, "hist")
        price = base * 0.6
        bars: list[PriceBar] = []
        today = datetime.now(timezone.utc).date()
        annual_drift = 0.09
        annual_vol = 0.28
        daily_drift = annual_drift / 252
        daily_vol = annual_vol / math.sqrt(252)
        for i in range(n, 0, -1):
            d = today - timedelta(days=i)
            if d.weekday() >= 5:
                continue
            shock = rng.gauss(daily_drift, daily_vol)
            price = max(price * (1 + shock), 1.0)
            o = price * (1 + rng.uniform(-0.006, 0.006))
            c = price
            h = max(o, c) * (1 + abs(rng.uniform(0, 0.01)))
            l = min(o, c) * (1 - abs(rng.uniform(0, 0.01)))
            vol = int(rng.uniform(0.2, 3.0) * 1_000_000)
            bars.append(PriceBar(datetime.combine(d, datetime.min.time(), tzinfo=timezone.utc), round(o, 2), round(h, 2), round(l, 2), round(c, 2), vol))
        # rescale the whole synthetic walk so it lands on today's base price
        # continuity -- avoids a discontinuous jump between the historical
        # random walk and the live/EOD quote (both DEMO, both must stay coherent).
        if bars:
            scale = base / bars[-1].close
            bars = [
                PriceBar(b.date, round(b.open * scale, 2), round(b.high * scale, 2),
                         round(b.low * scale, 2), round(b.close * scale, 2), b.volume)
                for b in bars
            ]
        if bars:
            q = self._synthetic_quote(symbol)
            bars[-1] = PriceBar(bars[-1].date, q.open or bars[-1].open, q.high or bars[-1].high, q.low or bars[-1].low, q.price, q.volume or bars[-1].volume)
        return PriceHistoryResult(symbol=symbol, bars=bars, status=DataStatus.DEMO, source="DemoProvider (synthetic)")

    # ---------- market status ----------
    def get_market_status(self) -> MarketStatus:
        now = datetime.now(timezone.utc)
        # PSX regular session ~ 09:15-15:30 PKT (UTC+5) on weekdays
        pkt = now + timedelta(hours=5)
        is_weekday = pkt.weekday() < 5
        minutes = pkt.hour * 60 + pkt.minute
        is_open = is_weekday and (9 * 60 + 15) <= minutes <= (15 * 60 + 30)
        return MarketStatus(
            session_state=MarketSessionState.OPEN if is_open else MarketSessionState.CLOSED,
            status=DataStatus.DEMO,
            as_of=now,
            source="DemoProvider (synthetic)",
            connection_ok=True,
            last_successful_update=now,
        )

    # ---------- fundamentals ----------
    def get_fundamentals(self, symbol: str) -> Fundamentals:
        rng = _seeded_rng(symbol, "fundamentals")
        constituent = next((c for c in BANK_UNIVERSE if c.symbol == symbol), None)
        if constituent is None:
            raise ValueError(f"Unknown demo symbol {symbol}")
        deposits = rng.uniform(900_000, 4_200_000) * 1_000_000  # PKR
        casa_ratio = rng.uniform(0.62, 0.92)
        advances = deposits * rng.uniform(0.38, 0.58)
        npl_ratio = rng.uniform(0.03, 0.09)
        nii = deposits * rng.uniform(0.028, 0.052)
        nfi = nii * rng.uniform(0.18, 0.42)
        opex = (nii + nfi) * rng.uniform(0.32, 0.48)
        pbt = (nii + nfi) - opex - (advances * npl_ratio * rng.uniform(0.05, 0.15))
        tax_rate = rng.uniform(0.42, 0.49)
        pat = pbt * (1 - tax_rate)
        eps = pat / constituent.shares_outstanding
        equity = deposits * rng.uniform(0.08, 0.14)
        car = rng.uniform(0.14, 0.21)
        dps = eps * rng.uniform(0.35, 0.65)
        history = []
        for yr_offset in range(4, 0, -1):
            hist_rng = _seeded_rng(symbol, f"div{yr_offset}")
            history.append({
                "period": f"FY{2026 - yr_offset}",
                "dividend_per_share": round(dps * (1 - 0.05 * yr_offset) * hist_rng.uniform(0.85, 1.1), 2),
            })
        return Fundamentals(
            symbol=symbol, period="FY2025", as_of=datetime(2025, 12, 31, tzinfo=timezone.utc),
            status=DataStatus.DEMO, source="DemoProvider (synthetic financial statements)",
            net_interest_income=round(nii, 0), non_interest_income=round(nfi, 0),
            profit_before_tax=round(pbt, 0), profit_after_tax=round(pat, 0),
            eps=round(eps, 2), eps_prior_period=round(eps * rng.uniform(0.85, 1.05), 2),
            total_deposits=round(deposits, 0), total_deposits_prior=round(deposits * rng.uniform(0.88, 0.98), 0),
            casa_deposits=round(deposits * casa_ratio, 0),
            total_advances=round(advances, 0), total_advances_prior=round(advances * rng.uniform(0.85, 0.97), 0),
            npls=round(advances * npl_ratio, 0), npl_provisions=round(advances * npl_ratio * rng.uniform(0.7, 1.05), 0),
            total_assets=round(deposits * rng.uniform(1.15, 1.35), 0), total_equity=round(equity, 0),
            capital_adequacy_ratio=round(car, 4),
            liquid_assets=round(deposits * rng.uniform(0.28, 0.48), 0),
            operating_expenses=round(opex, 0), total_income=round(nii + nfi, 0),
            shares_outstanding=constituent.shares_outstanding,
            book_value_per_share=round(equity / constituent.shares_outstanding, 2),
            dividend_per_share=round(dps, 2), dividend_history=history,
        )

    # ---------- announcements ----------
    def get_announcements(self, symbol: str | None = None, limit: int = 50) -> list[Announcement]:
        symbols = [symbol] if symbol else [c.symbol for c in BANK_UNIVERSE]
        categories = ["Financial Results", "Dividend", "Corporate Action", "PSX Announcement", "Regulatory", "Management"]
        out = []
        now = datetime.now(timezone.utc)
        for s in symbols:
            rng = _seeded_rng(s, "news")
            for i in range(min(limit, 4)):
                out.append(Announcement(
                    symbol=s, category=rng.choice(categories),
                    headline=f"{s}: sample demo announcement placeholder #{i+1}",
                    date=now - timedelta(days=i * 7 + rng.randint(0, 3)),
                    source="DemoProvider (synthetic placeholder)",
                    status=DataStatus.DEMO,
                ))
        return out[:limit]
