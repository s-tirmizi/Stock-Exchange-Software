"""
Bank-specific KPI formulas -- MASTER PROMPT #23 / #60.

These are deliberately NOT generic "stock fundamentals" formulas: banks are
analyzed on deposits, advances, net interest margin, and asset quality, not
on inventory turns or industrial margins. Every function returns None
(never 0, never a guess) when an input is missing, per MASTER PROMPT #57.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


def _safe_div(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b is None or b == 0:
        return None
    return a / b


def _growth(current: Optional[float], prior: Optional[float]) -> Optional[float]:
    if current is None or prior is None or prior == 0:
        return None
    return (current - prior) / prior


@dataclass
class BankingKPIs:
    nim: Optional[float]                     # Net interest margin (approx: NII / avg earning assets)
    casa_ratio: Optional[float]               # CASA deposits / total deposits
    deposit_growth: Optional[float]
    advances_growth: Optional[float]
    advances_to_deposits: Optional[float]
    npl_ratio: Optional[float]                # NPLs / total advances
    npl_coverage_ratio: Optional[float]       # Provisions / NPLs
    cost_to_income: Optional[float]           # Opex / (NII + non-interest income)
    roe: Optional[float]                      # PAT / avg equity
    roa: Optional[float]                      # PAT / avg total assets
    liquid_assets_ratio: Optional[float]      # Liquid assets / total deposits
    capital_adequacy_ratio: Optional[float]   # As disclosed


def compute_banking_kpis(f) -> BankingKPIs:
    """f: app.providers.base.Fundamentals (duck-typed)."""

    nim = _safe_div(f.net_interest_income, f.total_assets)  # approx proxy when avg earning assets unavailable
    casa_ratio = _safe_div(f.casa_deposits, f.total_deposits)
    deposit_growth = _growth(f.total_deposits, f.total_deposits_prior)
    advances_growth = _growth(f.total_advances, f.total_advances_prior)
    advances_to_deposits = _safe_div(f.total_advances, f.total_deposits)
    npl_ratio = _safe_div(f.npls, f.total_advances)
    npl_coverage_ratio = _safe_div(f.npl_provisions, f.npls)
    cost_to_income = _safe_div(f.operating_expenses, f.total_income)
    roe = _safe_div(f.profit_after_tax, f.total_equity)
    roa = _safe_div(f.profit_after_tax, f.total_assets)
    liquid_assets_ratio = _safe_div(f.liquid_assets, f.total_deposits)
    car = f.capital_adequacy_ratio

    return BankingKPIs(
        nim=nim, casa_ratio=casa_ratio, deposit_growth=deposit_growth,
        advances_growth=advances_growth, advances_to_deposits=advances_to_deposits,
        npl_ratio=npl_ratio, npl_coverage_ratio=npl_coverage_ratio,
        cost_to_income=cost_to_income, roe=roe, roa=roa,
        liquid_assets_ratio=liquid_assets_ratio, capital_adequacy_ratio=car,
    )
