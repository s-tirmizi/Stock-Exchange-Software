"""
SQLAlchemy models -- MASTER PROMPT #47.

Every row that stores a market-derived or fundamental value carries a
`source` and `as_of` (or equivalent period timestamp) column so the API/UI
can always show data freshness and provenance (MASTER PROMPT #46) and so
the frontend never has to guess whether a number is live, delayed,
historical, or demo.
"""

from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import (
    JSON, Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.db import Base


class DataStatusEnum(str, enum.Enum):
    LIVE = "LIVE"
    DELAYED = "DELAYED"
    HISTORICAL = "HISTORICAL"
    DEMO = "DEMO"
    UNAVAILABLE = "UNAVAILABLE"


class Bank(Base):
    __tablename__ = "banks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    sector: Mapped[str] = mapped_column(String(64), default="Commercial Banks")
    listed: Mapped[bool] = mapped_column(Boolean, default=True)
    shares_outstanding: Mapped[float | None] = mapped_column(Float, nullable=True)

    quotes: Mapped[list["BankQuote"]] = relationship(back_populates="bank")
    fundamentals: Mapped[list["BankFundamentals"]] = relationship(back_populates="bank")
    kpis: Mapped[list["BankKPI"]] = relationship(back_populates="bank")
    risk_snapshots: Mapped[list["BankRiskSnapshot"]] = relationship(back_populates="bank")
    scores: Mapped[list["BankScore"]] = relationship(back_populates="bank")


class BankQuote(Base):
    __tablename__ = "bank_quotes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    price: Mapped[float | None] = mapped_column(Float, nullable=True)
    change: Mapped[float | None] = mapped_column(Float, nullable=True)
    change_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    volume: Mapped[int | None] = mapped_column(Integer, nullable=True)
    open: Mapped[float | None] = mapped_column(Float, nullable=True)
    high: Mapped[float | None] = mapped_column(Float, nullable=True)
    low: Mapped[float | None] = mapped_column(Float, nullable=True)
    prev_close: Mapped[float | None] = mapped_column(Float, nullable=True)
    market_cap: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[DataStatusEnum] = mapped_column(Enum(DataStatusEnum), default=DataStatusEnum.UNAVAILABLE)
    source: Mapped[str] = mapped_column(String(128), default="unknown")
    as_of: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bank: Mapped["Bank"] = relationship(back_populates="quotes")


class BankOrderBook(Base):
    __tablename__ = "bank_order_books"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    bids_json: Mapped[dict] = mapped_column(JSON, default=list)
    asks_json: Mapped[dict] = mapped_column(JSON, default=list)
    status: Mapped[DataStatusEnum] = mapped_column(Enum(DataStatusEnum), default=DataStatusEnum.UNAVAILABLE)
    source: Mapped[str] = mapped_column(String(128), default="unknown")
    as_of: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    price: Mapped[float] = mapped_column(Float)
    quantity: Mapped[int] = mapped_column(Integer)
    side: Mapped[str | None] = mapped_column(String(4), nullable=True)
    status: Mapped[DataStatusEnum] = mapped_column(Enum(DataStatusEnum), default=DataStatusEnum.UNAVAILABLE)
    source: Mapped[str] = mapped_column(String(128), default="unknown")
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    date: Mapped[datetime] = mapped_column(DateTime, index=True)
    open: Mapped[float] = mapped_column(Float)
    high: Mapped[float] = mapped_column(Float)
    low: Mapped[float] = mapped_column(Float)
    close: Mapped[float] = mapped_column(Float)
    volume: Mapped[int] = mapped_column(Integer)
    status: Mapped[DataStatusEnum] = mapped_column(Enum(DataStatusEnum), default=DataStatusEnum.UNAVAILABLE)
    source: Mapped[str] = mapped_column(String(128), default="unknown")


class BankFundamentals(Base):
    __tablename__ = "bank_fundamentals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    period: Mapped[str] = mapped_column(String(16))  # e.g. FY2025, Q2FY2026
    net_interest_income: Mapped[float | None] = mapped_column(Float, nullable=True)
    non_interest_income: Mapped[float | None] = mapped_column(Float, nullable=True)
    profit_before_tax: Mapped[float | None] = mapped_column(Float, nullable=True)
    profit_after_tax: Mapped[float | None] = mapped_column(Float, nullable=True)
    eps: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_deposits: Mapped[float | None] = mapped_column(Float, nullable=True)
    casa_deposits: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_advances: Mapped[float | None] = mapped_column(Float, nullable=True)
    npls: Mapped[float | None] = mapped_column(Float, nullable=True)
    npl_provisions: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_assets: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_equity: Mapped[float | None] = mapped_column(Float, nullable=True)
    capital_adequacy_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    dividend_per_share: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[DataStatusEnum] = mapped_column(Enum(DataStatusEnum), default=DataStatusEnum.UNAVAILABLE)
    source: Mapped[str] = mapped_column(String(128), default="unknown")
    as_of: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bank: Mapped["Bank"] = relationship(back_populates="fundamentals")


class BankKPI(Base):
    """Derived banking KPIs (NIM, CASA, NPL ratio, etc.) -- computed by the
    banking_kpis analytics module and persisted for history/trend charts."""

    __tablename__ = "bank_kpis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    period: Mapped[str] = mapped_column(String(16))
    nim: Mapped[float | None] = mapped_column(Float, nullable=True)
    casa_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    deposit_growth: Mapped[float | None] = mapped_column(Float, nullable=True)
    advances_growth: Mapped[float | None] = mapped_column(Float, nullable=True)
    advances_to_deposits: Mapped[float | None] = mapped_column(Float, nullable=True)
    npl_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    npl_coverage_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    cost_to_income: Mapped[float | None] = mapped_column(Float, nullable=True)
    roe: Mapped[float | None] = mapped_column(Float, nullable=True)
    roa: Mapped[float | None] = mapped_column(Float, nullable=True)
    liquid_assets_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    capital_adequacy_ratio: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[str] = mapped_column(String(128), default="derived")
    as_of: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bank: Mapped["Bank"] = relationship(back_populates="kpis")


class BankRiskSnapshot(Base):
    __tablename__ = "bank_risk_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    market_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    credit_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    liquidity_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    capital_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    profitability_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    earnings_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    asset_quality_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    overall_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    detail_json: Mapped[dict] = mapped_column(JSON, default=dict)
    source: Mapped[str] = mapped_column(String(128), default="derived")
    as_of: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bank: Mapped["Bank"] = relationship(back_populates="risk_snapshots")


class BankScore(Base):
    __tablename__ = "bank_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bank_id: Mapped[int] = mapped_column(ForeignKey("banks.id"), index=True)
    overall_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    technical_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    fundamental_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    asset_quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    profitability_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    valuation_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    momentum_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    dividend_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    weights_json: Mapped[dict] = mapped_column(JSON, default=dict)
    explanation_json: Mapped[dict] = mapped_column(JSON, default=dict)
    as_of: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    bank: Mapped["Bank"] = relationship(back_populates="scores")


class Announcement(Base):
    __tablename__ = "announcements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), index=True)
    category: Mapped[str] = mapped_column(String(32))
    headline: Mapped[str] = mapped_column(String(512))
    link: Mapped[str | None] = mapped_column(String(512), nullable=True)
    source: Mapped[str] = mapped_column(String(128))
    status: Mapped[DataStatusEnum] = mapped_column(Enum(DataStatusEnum), default=DataStatusEnum.UNAVAILABLE)
    published_at: Mapped[datetime] = mapped_column(DateTime, index=True)


class NewsItem(Base):
    __tablename__ = "news_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str | None] = mapped_column(String(16), nullable=True, index=True)
    headline: Mapped[str] = mapped_column(String(512))
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_generated_summary: Mapped[bool] = mapped_column(Boolean, default=False)
    source: Mapped[str] = mapped_column(String(128))
    link: Mapped[str | None] = mapped_column(String(512), nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime, index=True)


class Watchlist(Base):
    __tablename__ = "watchlists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), index=True, default="default")
    symbol: Mapped[str] = mapped_column(String(16))
    added_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[str] = mapped_column(String(64), index=True, default="default")
    symbol: Mapped[str] = mapped_column(String(16))
    condition_type: Mapped[str] = mapped_column(String(32))  # e.g. MA20_CROSS, RSI_OVERBOUGHT, VOLUME_SPIKE
    condition_params: Mapped[dict] = mapped_column(JSON, default=dict)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_triggered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Backtest(Base):
    __tablename__ = "backtests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128))
    strategy: Mapped[str] = mapped_column(String(32))  # technical | fundamental | composite
    universe: Mapped[str] = mapped_column(String(64), default="Commercial Banks")
    start_date: Mapped[datetime] = mapped_column(DateTime)
    end_date: Mapped[datetime] = mapped_column(DateTime)
    rebalance: Mapped[str] = mapped_column(String(16))  # daily | weekly | monthly
    transaction_cost_bps: Mapped[float] = mapped_column(Float, default=5.0)
    params_json: Mapped[dict] = mapped_column(JSON, default=dict)
    results_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ModelEvaluation(Base):
    __tablename__ = "model_evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), index=True)
    model_name: Mapped[str] = mapped_column(String(64))
    validation_method: Mapped[str] = mapped_column(String(32))  # walk_forward | expanding_window
    mae: Mapped[float | None] = mapped_column(Float, nullable=True)
    rmse: Mapped[float | None] = mapped_column(Float, nullable=True)
    directional_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    precision: Mapped[float | None] = mapped_column(Float, nullable=True)
    recall: Mapped[float | None] = mapped_column(Float, nullable=True)
    benchmark_directional_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    beats_benchmark: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    feature_importance_json: Mapped[dict] = mapped_column(JSON, default=dict)
    trained_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
