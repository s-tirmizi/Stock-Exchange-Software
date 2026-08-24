"""
Bank valuation metrics + peer percentile -- MASTER PROMPT #24.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


def _safe_div(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or b == 0:
        return None
    return a / b


@dataclass
class ValuationMetrics:
    pe: Optional[float]
    pb: Optional[float]
    dividend_yield: Optional[float]
    market_cap: Optional[float]
    eps: Optional[float]


def compute_valuation(price: Optional[float], f) -> ValuationMetrics:
    pe = _safe_div(price, f.eps) if (price and f.eps and f.eps > 0) else None
    pb = _safe_div(price, f.book_value_per_share)
    market_cap = price * f.shares_outstanding if (price and f.shares_outstanding) else None
    dividend_yield = _safe_div(f.dividend_per_share, price)
    return ValuationMetrics(pe=pe, pb=pb, dividend_yield=dividend_yield, market_cap=market_cap, eps=f.eps)


def percentile_rank(value: Optional[float], peer_values: list[Optional[float]], lower_is_better: bool = False) -> Optional[float]:
    """Percentile of `value` among peer_values (0-100). None-safe."""
    if value is None:
        return None
    clean = [v for v in peer_values if v is not None]
    if not clean:
        return None
    below = sum(1 for v in clean if (v < value if not lower_is_better else v > value))
    pct = round(100 * below / len(clean), 1)
    return pct


def peer_median(values: list[Optional[float]]) -> Optional[float]:
    clean = sorted(v for v in values if v is not None)
    if not clean:
        return None
    n = len(clean)
    mid = n // 2
    if n % 2 == 0:
        return (clean[mid - 1] + clean[mid]) / 2
    return clean[mid]
