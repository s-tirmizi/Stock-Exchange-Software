"""Commercial Banks sector-level aggregates -- MASTER PROMPT #13/#41."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class SectorBreadth:
    advancing: int
    declining: int
    unchanged: int


def compute_breadth(quotes: list) -> SectorBreadth:
    adv = sum(1 for q in quotes if (q.change_pct or 0) > 0)
    dec = sum(1 for q in quotes if (q.change_pct or 0) < 0)
    unch = len(quotes) - adv - dec
    return SectorBreadth(advancing=adv, declining=dec, unchanged=unch)


def compute_sector_performance(quotes: list) -> Optional[float]:
    """Market-cap-weighted average daily return across the sector.
    Documented methodology (MASTER PROMPT #13): weight_i = market_cap_i / sum(market_cap),
    sector_return = sum(weight_i * change_pct_i). Falls back to a simple
    average when market caps are unavailable for any constituent."""
    caps = [q.market_cap for q in quotes]
    if all(c is not None for c in caps) and sum(caps) > 0:
        total = sum(caps)
        return round(sum((q.market_cap / total) * (q.change_pct or 0) for q in quotes), 2)
    changes = [q.change_pct for q in quotes if q.change_pct is not None]
    if not changes:
        return None
    return round(sum(changes) / len(changes), 2)


def compute_sector_volume(quotes: list) -> Optional[int]:
    vols = [q.volume for q in quotes if q.volume is not None]
    if not vols:
        return None
    return sum(vols)
