"""
Bank Risk Profile -- MASTER PROMPT #25.

Produces a 0-100 score per risk category plus the metric(s) behind it. A
category with no underlying data returns score=None and an explicit
"Data unavailable" explanation rather than a fabricated number (#57).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class RiskFactor:
    category: str
    score: Optional[float]  # 0 (highest risk) - 100 (lowest risk)
    metric_name: str
    metric_value: Optional[float]
    trend: Optional[str]  # "improving" | "stable" | "deteriorating" | None
    explanation: str
    source: str
    as_of: Optional[str]


def _clip(x: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, x))


def _score_from_ratio(value: Optional[float], good: float, bad: float, lower_is_better: bool) -> Optional[float]:
    """Linear-map a ratio between a 'good' and 'bad' anchor to a 0-100 score."""
    if value is None:
        return None
    if lower_is_better:
        if value <= good:
            return 100.0
        if value >= bad:
            return 0.0
        return _clip(100 * (bad - value) / (bad - good))
    else:
        if value >= good:
            return 100.0
        if value <= bad:
            return 0.0
        return _clip(100 * (value - bad) / (good - bad))


def compute_bank_risk(kpis, quote_volatility: Optional[float], drawdown: Optional[float], source: str, as_of: Optional[str]) -> list[RiskFactor]:
    factors: list[RiskFactor] = []

    # Market risk: annualized volatility of returns
    market_score = _score_from_ratio(quote_volatility, good=0.18, bad=0.55, lower_is_better=True)
    factors.append(RiskFactor(
        category="Market Risk", score=market_score, metric_name="Annualized volatility",
        metric_value=quote_volatility, trend=None,
        explanation="Derived from trailing daily return volatility." if quote_volatility is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    # Credit risk: NPL ratio
    npl_score = _score_from_ratio(kpis.npl_ratio, good=0.03, bad=0.12, lower_is_better=True)
    factors.append(RiskFactor(
        category="Credit Risk", score=npl_score, metric_name="NPL ratio",
        metric_value=kpis.npl_ratio, trend=None,
        explanation="Non-performing loans as a share of total advances." if kpis.npl_ratio is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    # Asset quality: NPL coverage
    coverage_score = _score_from_ratio(kpis.npl_coverage_ratio, good=1.1, bad=0.4, lower_is_better=False)
    factors.append(RiskFactor(
        category="Asset Quality Risk", score=coverage_score, metric_name="NPL coverage ratio",
        metric_value=kpis.npl_coverage_ratio, trend=None,
        explanation="Provisions held against non-performing loans." if kpis.npl_coverage_ratio is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    # Liquidity risk: liquid assets ratio + advances/deposits
    liquidity_score = _score_from_ratio(kpis.liquid_assets_ratio, good=0.4, bad=0.15, lower_is_better=False)
    factors.append(RiskFactor(
        category="Liquidity Risk", score=liquidity_score, metric_name="Liquid assets / deposits",
        metric_value=kpis.liquid_assets_ratio, trend=None,
        explanation="Share of deposits covered by liquid assets." if kpis.liquid_assets_ratio is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    # Capital risk: CAR vs regulatory minimum (SBP minimum CAR is 11.5%+buffers; used as informational anchor)
    car_score = _score_from_ratio(kpis.capital_adequacy_ratio, good=0.17, bad=0.115, lower_is_better=False)
    factors.append(RiskFactor(
        category="Capital Risk", score=car_score, metric_name="Capital adequacy ratio",
        metric_value=kpis.capital_adequacy_ratio, trend=None,
        explanation="Disclosed CAR relative to regulatory minimum." if kpis.capital_adequacy_ratio is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    # Profitability risk: ROE
    roe_score = _score_from_ratio(kpis.roe, good=0.22, bad=0.05, lower_is_better=False)
    factors.append(RiskFactor(
        category="Profitability Risk", score=roe_score, metric_name="Return on equity",
        metric_value=kpis.roe, trend=None,
        explanation="Lower/negative ROE increases profitability risk." if kpis.roe is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    # Earnings risk: cost-to-income (efficiency / earnings stability proxy)
    cti_score = _score_from_ratio(kpis.cost_to_income, good=0.35, bad=0.65, lower_is_better=True)
    factors.append(RiskFactor(
        category="Earnings Risk", score=cti_score, metric_name="Cost-to-income ratio",
        metric_value=kpis.cost_to_income, trend=None,
        explanation="Higher cost-to-income implies weaker earnings resilience." if kpis.cost_to_income is not None else "Data unavailable.",
        source=source, as_of=as_of,
    ))

    return factors


def overall_risk_score(factors: list[RiskFactor]) -> Optional[float]:
    scored = [f.score for f in factors if f.score is not None]
    if not scored:
        return None
    return round(sum(scored) / len(scored), 1)
