"""
Earnings & profitability metrics -- MASTER PROMPT #23.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


def _safe_div(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or b == 0:
        return None
    return a / b


@dataclass
class EarningsMetrics:
    net_interest_income: Optional[float]
    non_interest_income: Optional[float]
    profit_before_tax: Optional[float]
    profit_after_tax: Optional[float]
    eps: Optional[float]
    eps_growth: Optional[float]
    net_margin: Optional[float]  # PAT / total income, where meaningful for a bank


def compute_earnings_metrics(f) -> EarningsMetrics:
    eps_growth = None
    if f.eps is not None and f.eps_prior_period not in (None, 0):
        eps_growth = (f.eps - f.eps_prior_period) / abs(f.eps_prior_period)

    net_margin = _safe_div(f.profit_after_tax, f.total_income)

    return EarningsMetrics(
        net_interest_income=f.net_interest_income,
        non_interest_income=f.non_interest_income,
        profit_before_tax=f.profit_before_tax,
        profit_after_tax=f.profit_after_tax,
        eps=f.eps,
        eps_growth=eps_growth,
        net_margin=net_margin,
    )
