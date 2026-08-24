"""
Research Score engine -- MASTER PROMPT #34 / #35.

Transparent, component-weighted composite score with a "why this score"
explanation that only cites metrics actually computed (never invented).
Weights are configurable (see DEFAULT_WEIGHTS) via /api/settings or env.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

DEFAULT_WEIGHTS = {
    "technical": 0.20,
    "fundamental": 0.25,
    "asset_quality": 0.15,
    "profitability": 0.10,
    "valuation": 0.10,
    "momentum": 0.05,
    "risk": 0.10,
    "dividend": 0.05,
}


@dataclass
class ScoreComponents:
    technical: Optional[float] = None
    fundamental: Optional[float] = None
    asset_quality: Optional[float] = None
    profitability: Optional[float] = None
    valuation: Optional[float] = None
    momentum: Optional[float] = None
    risk: Optional[float] = None
    dividend: Optional[float] = None


@dataclass
class ScoreResult:
    overall: Optional[float]
    components: ScoreComponents
    weights: dict
    label: str
    positive_factors: list[str] = field(default_factory=list)
    negative_factors: list[str] = field(default_factory=list)


def _label_for(score: Optional[float]) -> str:
    if score is None:
        return "Insufficient Data"
    if score >= 75:
        return "Strong Research Profile"
    if score >= 55:
        return "Positive Research Profile"
    if score >= 40:
        return "Neutral Research Profile"
    return "Weak Research Profile"


def compute_overall_score(components: ScoreComponents, weights: dict = None) -> ScoreResult:
    weights = weights or DEFAULT_WEIGHTS
    total_weight = 0.0
    weighted_sum = 0.0
    comp_dict = components.__dict__
    for key, weight in weights.items():
        val = comp_dict.get(key)
        if val is not None:
            weighted_sum += val * weight
            total_weight += weight
    overall = round(weighted_sum / total_weight, 1) if total_weight > 0 else None
    return ScoreResult(overall=overall, components=components, weights=weights, label=_label_for(overall))


def explain_score(components: ScoreComponents, kpi_notes: dict) -> tuple[list[str], list[str]]:
    """kpi_notes: dict of metric_name -> (value, is_positive: bool|None, description).
    Only cites metrics actually supplied -- never invents factors."""
    positive, negative = [], []
    for name, (value, is_positive, description) in kpi_notes.items():
        if value is None or is_positive is None:
            continue
        line = f"{description} ({name}: {value})"
        (positive if is_positive else negative).append(line)
    return positive, negative
