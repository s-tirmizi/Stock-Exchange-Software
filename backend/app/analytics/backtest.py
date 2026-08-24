"""
Backtesting engine -- MASTER PROMPT #51.

Backtests a technical / fundamental / composite score-based strategy over
the Commercial Banks universe with configurable rebalance frequency and
transaction costs. Guards against look-ahead bias by only using signal
values computed from data available strictly BEFORE the rebalance date
(the caller supplies a signal_fn(symbol, as_of_date) -> score that must
itself only look backward -- this module does not fabricate point-in-time
fundamentals, so fundamental/composite backtests are only as leak-free as
the caller's signal function).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Optional

import numpy as np
import pandas as pd


@dataclass
class BacktestConfig:
    universe: list[str]
    start_date: datetime
    end_date: datetime
    rebalance: str = "monthly"  # daily | weekly | monthly
    transaction_cost_bps: float = 5.0
    top_n: int = 3  # long the top N scored banks each rebalance


@dataclass
class BacktestResult:
    cagr: Optional[float]
    total_return: Optional[float]
    volatility: Optional[float]
    sharpe: Optional[float]
    sortino: Optional[float]
    max_drawdown: Optional[float]
    turnover: Optional[float]
    win_rate: Optional[float]
    equity_curve: list[dict] = field(default_factory=list)
    rebalance_log: list[dict] = field(default_factory=list)


REBALANCE_DAYS = {"daily": 1, "weekly": 5, "monthly": 21}


def run_backtest(
    price_frames: dict[str, pd.DataFrame],  # symbol -> DataFrame[date, close], strictly historical bars
    signal_fn: Callable[[str, pd.Timestamp], Optional[float]],
    config: BacktestConfig,
    risk_free_rate: float = 0.11,
) -> BacktestResult:
    # Build a unified, sorted trading-date index from the union of bars in
    # range, so we never rebalance on a date with no closing price.
    all_dates = sorted(set().union(*[
        set(df["date"]) for df in price_frames.values()
    ])) if price_frames else []
    all_dates = [d for d in all_dates if config.start_date <= d <= config.end_date]
    if len(all_dates) < 10:
        return BacktestResult(None, None, None, None, None, None, None, None)

    step = REBALANCE_DAYS.get(config.rebalance, 21)
    rebalance_dates = all_dates[::step]

    close_lookup = {
        sym: df.set_index("date")["close"].to_dict() for sym, df in price_frames.items()
    }

    equity = 1.0
    equity_curve = []
    rebalance_log = []
    prev_holdings: set[str] = set()
    daily_returns = []
    total_turnover = 0.0
    n_rebalances = 0

    for i, date in enumerate(all_dates):
        if date in rebalance_dates:
            # signal_fn must only use information available as-of `date`
            # (point-in-time) -- backtest does not peek ahead.
            scored = []
            for sym in config.universe:
                score = signal_fn(sym, date)
                if score is not None and date in close_lookup.get(sym, {}):
                    scored.append((sym, score))
            scored.sort(key=lambda x: x[1], reverse=True)
            new_holdings = {sym for sym, _ in scored[: config.top_n]}

            changed = len(new_holdings.symmetric_difference(prev_holdings))
            cost = (config.transaction_cost_bps / 10_000) * changed
            equity *= (1 - cost)
            total_turnover += len(new_holdings.symmetric_difference(prev_holdings))
            n_rebalances += 1
            rebalance_log.append({"date": str(date), "holdings": sorted(new_holdings), "scores": dict(scored)})
            prev_holdings = new_holdings

        if i > 0 and prev_holdings:
            prev_date = all_dates[i - 1]
            period_returns = []
            for sym in prev_holdings:
                p0 = close_lookup.get(sym, {}).get(prev_date)
                p1 = close_lookup.get(sym, {}).get(date)
                if p0 and p1:
                    period_returns.append((p1 - p0) / p0)
            if period_returns:
                r = float(np.mean(period_returns))
                equity *= (1 + r)
                daily_returns.append(r)

        equity_curve.append({"date": str(date), "equity": round(equity, 5)})

    if not daily_returns:
        return BacktestResult(None, None, None, None, None, None, None, None, equity_curve, rebalance_log)

    returns = pd.Series(daily_returns)
    total_return = equity - 1.0
    n_periods = len(all_dates)
    years = max(n_periods / 252, 1 / 252)
    cagr = (equity ** (1 / years)) - 1 if equity > 0 else None

    ann_factor = 252 / max(1, step)
    vol = float(returns.std() * np.sqrt(ann_factor)) if len(returns) > 1 else None
    excess = returns - (risk_free_rate / ann_factor)
    sharpe = float((excess.mean() / excess.std()) * np.sqrt(ann_factor)) if excess.std() not in (0, None) and len(returns) > 1 else None
    downside = returns[returns < 0]
    sortino = float((excess.mean() / downside.std()) * np.sqrt(ann_factor)) if len(downside) > 1 and downside.std() != 0 else None

    equity_series = pd.Series([e["equity"] for e in equity_curve])
    cum_max = equity_series.cummax()
    dd = ((equity_series - cum_max) / cum_max).min()

    win_rate = float((returns > 0).mean()) if len(returns) > 0 else None
    turnover = round(total_turnover / max(1, n_rebalances), 3)

    return BacktestResult(
        cagr=round(cagr, 4) if cagr is not None else None,
        total_return=round(total_return, 4),
        volatility=round(vol, 4) if vol is not None else None,
        sharpe=round(sharpe, 3) if sharpe is not None else None,
        sortino=round(sortino, 3) if sortino is not None else None,
        max_drawdown=round(float(dd), 4) if dd is not None else None,
        turnover=turnover,
        win_rate=round(win_rate, 3) if win_rate is not None else None,
        equity_curve=equity_curve,
        rebalance_log=rebalance_log,
    )
