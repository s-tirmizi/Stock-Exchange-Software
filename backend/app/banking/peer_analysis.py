"""Cross-bank peer comparison helpers -- MASTER PROMPT #39/#24."""

from __future__ import annotations

from typing import Optional

from app.banking.bank_valuation import peer_median, percentile_rank

COMPARISON_FIELDS = [
    "price", "market_cap", "pe", "pb", "roe", "roa", "eps_growth",
    "dividend_yield", "nim", "casa_ratio", "advances_growth", "deposit_growth",
    "npl_ratio", "npl_coverage_ratio", "capital_adequacy_ratio",
    "technical_score", "fundamental_score", "overall_score", "risk_score",
]


def build_comparison_matrix(bank_rows: list[dict]) -> dict:
    """bank_rows: list of {symbol, **metrics}. Returns matrix + sector medians."""
    medians = {}
    for field in COMPARISON_FIELDS:
        medians[field] = peer_median([row.get(field) for row in bank_rows])

    enriched = []
    for row in bank_rows:
        percentiles = {}
        for field in COMPARISON_FIELDS:
            lower_is_better = field in ("pe", "pb", "npl_ratio", "risk_score")
            percentiles[field] = percentile_rank(row.get(field), [r.get(field) for r in bank_rows], lower_is_better=lower_is_better)
        enriched.append({**row, "percentiles": percentiles})

    return {"rows": enriched, "sector_medians": medians}
