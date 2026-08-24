"""
Technical indicators -- adapted from the ai-stock-dashboard reference
project's indicator layer (MASTER PROMPT #2), reimplemented with pandas over
a symbol's PriceHistoryResult. Kept generic (indicators don't know about
banking) but consumed by app.banking modules for the banking-specific
scoring/risk layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd


def bars_to_df(bars: list) -> pd.DataFrame:
    df = pd.DataFrame([{
        "date": b.date, "open": b.open, "high": b.high, "low": b.low,
        "close": b.close, "volume": b.volume,
    } for b in bars])
    if not df.empty:
        df = df.sort_values("date").reset_index(drop=True)
    return df


def sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window).mean()


def ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


def rsi(series: pd.Series, window: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window).mean()
    avg_loss = loss.rolling(window).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ema_fast = ema(series, fast)
    ema_slow = ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    hist = macd_line - signal_line
    return macd_line, signal_line, hist


def bollinger_bands(series: pd.Series, window: int = 20, num_std: float = 2.0):
    mid = sma(series, window)
    std = series.rolling(window).std()
    upper = mid + num_std * std
    lower = mid - num_std * std
    return upper, mid, lower


def stochastic(df: pd.DataFrame, k_window: int = 14, d_window: int = 3):
    low_min = df["low"].rolling(k_window).min()
    high_max = df["high"].rolling(k_window).max()
    k = 100 * (df["close"] - low_min) / (high_max - low_min).replace(0, np.nan)
    d = k.rolling(d_window).mean()
    return k, d


def atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
    high_low = df["high"] - df["low"]
    high_close = (df["high"] - df["close"].shift()).abs()
    low_close = (df["low"] - df["close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return tr.rolling(window).mean()


def volume_sma(series: pd.Series, window: int = 20) -> pd.Series:
    return series.rolling(window).mean()


def relative_volume(df: pd.DataFrame, window: int = 20) -> pd.Series:
    return df["volume"] / volume_sma(df["volume"], window).replace(0, np.nan)


def returns(series: pd.Series) -> pd.Series:
    return series.pct_change()


def annualized_volatility(series: pd.Series, trading_days: int = 252) -> Optional[float]:
    r = returns(series).dropna()
    if len(r) < 5:
        return None
    return round(float(r.std() * np.sqrt(trading_days)), 4)


def sharpe_ratio(series: pd.Series, risk_free_rate: float = 0.11, trading_days: int = 252) -> Optional[float]:
    """MASTER PROMPT #21: Sharpe ratio. risk_free_rate defaults to an
    approximate Pakistan T-bill-level annual rate; should be overridden by
    config (settings) when available rather than hardcoded in production."""
    r = returns(series).dropna()
    if len(r) < 5:
        return None
    excess = r - (risk_free_rate / trading_days)
    if excess.std() == 0:
        return None
    return round(float((excess.mean() / excess.std()) * np.sqrt(trading_days)), 3)


def max_drawdown(series: pd.Series) -> Optional[float]:
    if series.empty:
        return None
    cum_max = series.cummax()
    dd = (series - cum_max) / cum_max
    return round(float(dd.min()), 4)


def momentum(series: pd.Series, window: int = 20) -> Optional[float]:
    if len(series) <= window:
        return None
    return round(float((series.iloc[-1] / series.iloc[-window - 1]) - 1), 4)


def trend_strength(df: pd.DataFrame) -> Optional[float]:
    """0-100 composite: price vs SMA50/SMA200 alignment + RSI midpoint distance."""
    if len(df) < 60:
        return None
    close = df["close"]
    sma50 = sma(close, 50).iloc[-1]
    sma200 = sma(close, 200).iloc[-1] if len(df) >= 200 else None
    px = close.iloc[-1]
    score = 50.0
    if not pd.isna(sma50):
        score += 15 if px > sma50 else -15
    if sma200 is not None and not pd.isna(sma200):
        score += 15 if px > sma200 else -15
    if sma200 is not None and not pd.isna(sma200) and not pd.isna(sma50):
        score += 10 if sma50 > sma200 else -10
    return round(max(0.0, min(100.0, score)), 1)


@dataclass
class TechnicalSnapshot:
    price: Optional[float]
    rsi_14: Optional[float]
    macd: Optional[float]
    macd_signal: Optional[float]
    macd_hist: Optional[float]
    sma20: Optional[float]
    sma50: Optional[float]
    sma200: Optional[float]
    ema20: Optional[float]
    bb_upper: Optional[float]
    bb_mid: Optional[float]
    bb_lower: Optional[float]
    stoch_k: Optional[float]
    stoch_d: Optional[float]
    atr_14: Optional[float]
    volume_sma20: Optional[float]
    relative_volume: Optional[float]
    momentum_20d: Optional[float]
    volatility_annualized: Optional[float]
    max_drawdown: Optional[float]
    sharpe_ratio: Optional[float]
    trend_strength: Optional[float]


def _last(series: pd.Series) -> Optional[float]:
    if series is None or series.empty:
        return None
    v = series.iloc[-1]
    return None if pd.isna(v) else round(float(v), 4)


def compute_technical_snapshot(bars: list) -> Optional[TechnicalSnapshot]:
    df = bars_to_df(bars)
    if df.empty or len(df) < 5:
        return None
    close = df["close"]
    macd_line, signal_line, hist = macd(close)
    bb_u, bb_m, bb_l = bollinger_bands(close)
    k, d = stochastic(df)
    return TechnicalSnapshot(
        price=_last(close),
        rsi_14=_last(rsi(close)),
        macd=_last(macd_line), macd_signal=_last(signal_line), macd_hist=_last(hist),
        sma20=_last(sma(close, 20)), sma50=_last(sma(close, 50)), sma200=_last(sma(close, 200)),
        ema20=_last(ema(close, 20)),
        bb_upper=_last(bb_u), bb_mid=_last(bb_m), bb_lower=_last(bb_l),
        stoch_k=_last(k), stoch_d=_last(d),
        atr_14=_last(atr(df)),
        volume_sma20=_last(volume_sma(df["volume"])),
        relative_volume=_last(relative_volume(df)),
        momentum_20d=momentum(close),
        volatility_annualized=annualized_volatility(close),
        max_drawdown=max_drawdown(close),
        sharpe_ratio=sharpe_ratio(close),
        trend_strength=trend_strength(df),
    )


def technical_score_from_snapshot(snap: TechnicalSnapshot) -> Optional[float]:
    """0-100 composite used as the 'Technical' component of the overall
    research score. Transparent, rule-based -- not the ML model."""
    if snap is None:
        return None
    pts, weight = 0.0, 0.0

    if snap.rsi_14 is not None:
        # reward RSI in the healthy 40-65 band, penalize extremes
        dist = abs(snap.rsi_14 - 52.5)
        pts += max(0, 100 - dist * 1.8); weight += 1
    if snap.trend_strength is not None:
        pts += snap.trend_strength; weight += 1
    if snap.macd_hist is not None:
        pts += 65 if snap.macd_hist > 0 else 35; weight += 1
    if snap.momentum_20d is not None:
        pts += max(0, min(100, 50 + snap.momentum_20d * 300)); weight += 1
    if snap.relative_volume is not None:
        pts += max(0, min(100, 50 + (snap.relative_volume - 1) * 40)); weight += 1

    if weight == 0:
        return None
    return round(pts / weight, 1)
