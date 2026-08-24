"""
Ties provider data + banking analytics + scoring into the response shapes
the API layer serves. Central place so every endpoint (ranking, screener,
heatmap, company detail) computes a bank's numbers the same way.
"""

from __future__ import annotations

from typing import Optional

from app.analytics.technicals import compute_technical_snapshot, technical_score_from_snapshot
from app.banking.bank_risk import compute_bank_risk, overall_risk_score
from app.banking.bank_scoring import ScoreComponents, compute_overall_score, explain_score
from app.banking.bank_valuation import compute_valuation
from app.banking.banking_kpis import compute_banking_kpis
from app.providers.base import DataStatus, MarketDataProvider


def build_bank_profile(provider: MarketDataProvider, symbol: str, weights: Optional[dict] = None) -> dict:
    quote = provider.get_quote(symbol)
    history = provider.get_history(symbol, period="1Y")
    fundamentals = provider.get_fundamentals(symbol)

    snap = compute_technical_snapshot(history.bars) if history.bars else None
    kpis = compute_banking_kpis(fundamentals)
    valuation = compute_valuation(quote.price, fundamentals)
    risk_factors = compute_bank_risk(
        kpis, snap.volatility_annualized if snap else None, snap.max_drawdown if snap else None,
        source=fundamentals.source, as_of=str(fundamentals.as_of) if fundamentals.as_of else None,
    )
    risk_score = overall_risk_score(risk_factors)
    technical_score = technical_score_from_snapshot(snap) if snap else None

    # Fundamental score: blend of profitability + growth signal (0-100),
    # transparent linear mapping, None-safe.
    def scale(v, good, bad):
        if v is None:
            return None
        if good > bad:
            return max(0, min(100, 100 * (v - bad) / (good - bad)))
        return max(0, min(100, 100 * (bad - v) / (bad - good)))

    profitability_score = scale(kpis.roe, 0.24, 0.04)
    asset_quality_score = scale(kpis.npl_ratio, 0.03, 0.12)
    fundamental_components = [c for c in [profitability_score, asset_quality_score, scale(kpis.cost_to_income, 0.35, 0.65)] if c is not None]
    fundamental_score = round(sum(fundamental_components) / len(fundamental_components), 1) if fundamental_components else None

    valuation_score = scale(valuation.pe, 6, 16) if valuation.pe else None
    momentum_score = scale(snap.momentum_20d, 0.08, -0.08) if snap else None
    dividend_score = scale(valuation.dividend_yield, 0.10, 0.0) if valuation.dividend_yield is not None else None

    components = ScoreComponents(
        technical=technical_score, fundamental=fundamental_score, asset_quality=asset_quality_score,
        profitability=profitability_score, valuation=valuation_score, momentum=momentum_score,
        risk=risk_score, dividend=dividend_score,
    )
    score_result = compute_overall_score(components, weights)

    kpi_notes = {
        "ROE": (kpis.roe, (kpis.roe or 0) > 0.15 if kpis.roe is not None else None, "Return on equity"),
        "NPL ratio": (kpis.npl_ratio, (kpis.npl_ratio or 1) < 0.06 if kpis.npl_ratio is not None else None, "Asset quality (NPL ratio)"),
        "NPL coverage": (kpis.npl_coverage_ratio, (kpis.npl_coverage_ratio or 0) > 0.85 if kpis.npl_coverage_ratio is not None else None, "NPL coverage remains adequate" if (kpis.npl_coverage_ratio or 0) > 0.85 else "NPL coverage is thin"),
        "Price vs SMA200": (snap.price if snap else None, (snap.price or 0) > (snap.sma200 or 0) if snap and snap.sma200 else None, "Price above 200-day moving average" if snap and snap.sma200 and snap.price > snap.sma200 else "Price below 200-day moving average"),
        "Valuation (P/E)": (valuation.pe, (valuation.pe or 99) < 10 if valuation.pe is not None else None, "Valuation looks reasonable" if valuation.pe and valuation.pe < 10 else "Valuation appears elevated"),
        "Volatility": (snap.volatility_annualized if snap else None, (snap.volatility_annualized or 1) < 0.3 if snap and snap.volatility_annualized is not None else None, "Volatility is contained" if snap and snap.volatility_annualized and snap.volatility_annualized < 0.3 else "Volatility has increased"),
    }
    positive, negative = explain_score(components, kpi_notes)

    return {
        "symbol": symbol,
        "quote": quote,
        "technicals": snap,
        "fundamentals": fundamentals,
        "kpis": kpis,
        "valuation": valuation,
        "risk_factors": risk_factors,
        "risk_score": risk_score,
        "score": score_result,
        "positive_factors": positive,
        "negative_factors": negative,
        "data_status": quote.status.value if isinstance(quote.status, DataStatus) else quote.status,
    }
