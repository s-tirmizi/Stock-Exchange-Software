"""
AI Research Assistant -- MASTER PROMPT #33.

Architecture (as specified):
  Realtime/Historical Data -> Analytics Engine -> Banking KPI Engine ->
  Scoring Engine -> Structured JSON -> AI -> Research Explanation

The critical constraint: the LLM (or, in the absence of an API key, the
rule-based fallback below) must NEVER invent prices, ratios, KPIs,
order-book values, announcements, or news. It only narrates a
`ResearchContext` payload assembled entirely from already-computed,
sourced values. Any field missing from the context is rendered as
"Data unavailable." -- never guessed.

If ANTHROPIC_API_KEY is set, `generate_narrative` calls Claude with a
strict system prompt that forbids introducing numbers not present in the
JSON context. If no key is configured, a deterministic template-based
narrative is produced instead so the feature still works with zero
external dependency in demo mode.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class ResearchContext:
    symbol: str
    bank_name: str
    as_of: Optional[str]
    quote: dict
    technicals: dict
    kpis: dict
    valuation: dict
    risk: dict
    score: dict
    data_status: str  # LIVE | DELAYED | HISTORICAL | DEMO


SYSTEM_PROMPT = (
    "You are the PSX NOVA research narration engine for Pakistan Commercial "
    "Banks. You will be given a JSON object containing already-verified "
    "metrics for one bank. Write a concise equity-research-style summary "
    "(under 180 words) using ONLY the numbers present in the JSON. Never "
    "invent a price, ratio, KPI, order-book value, announcement, or news "
    "item that is not in the JSON. If a field is null or missing, say "
    "'Data unavailable' for that point instead of guessing. Do not present "
    "this as a guaranteed prediction. Label the response as AI-generated."
)


def _rule_based_narrative(ctx: ResearchContext) -> str:
    lines = [f"{ctx.symbol} ({ctx.bank_name}) -- AI-generated research note. Data status: {ctx.data_status}."]

    price = ctx.quote.get("price")
    change_pct = ctx.quote.get("change_pct")
    if price is not None:
        direction = "up" if (change_pct or 0) >= 0 else "down"
        lines.append(f"Trading at Rs {price}, {direction} {abs(change_pct) if change_pct is not None else 'Data unavailable'}% on the day.")
    else:
        lines.append("Current price: Data unavailable.")

    overall = ctx.score.get("overall")
    label = ctx.score.get("label")
    if overall is not None:
        lines.append(f"Overall research score is {overall}/100 ({label}).")
    else:
        lines.append("Overall research score: Data unavailable.")

    npl = ctx.kpis.get("npl_ratio")
    roe = ctx.kpis.get("roe")
    if npl is not None:
        lines.append(f"NPL ratio stands at {round(npl * 100, 2)}%.")
    if roe is not None:
        lines.append(f"ROE is {round(roe * 100, 2)}%.")

    pe = ctx.valuation.get("pe")
    if pe is not None:
        lines.append(f"Trading at a P/E of {pe}.")

    risk_score = ctx.risk.get("overall_risk_score")
    if risk_score is not None:
        lines.append(f"Composite risk score: {risk_score}/100 (higher is lower risk).")

    lines.append("This is not a guaranteed prediction; verify against the underlying metrics and disclosures.")
    return " ".join(lines)


def generate_narrative(ctx: ResearchContext) -> dict:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    payload = json.dumps(asdict(ctx), default=str)

    if not api_key:
        return {
            "narrative": _rule_based_narrative(ctx),
            "generator": "rule-based-fallback (no ANTHROPIC_API_KEY configured)",
            "ai_generated": True,
            "grounded_context": json.loads(payload),
        }

    try:
        import anthropic  # imported lazily; optional dependency

        client = anthropic.Anthropic(api_key=api_key)
        model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")
        resp = client.messages.create(
            model=model,
            max_tokens=400,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": payload}],
        )
        text = "".join(block.text for block in resp.content if getattr(block, "type", None) == "text")
        return {
            "narrative": text or _rule_based_narrative(ctx),
            "generator": f"anthropic:{model}",
            "ai_generated": True,
            "grounded_context": json.loads(payload),
        }
    except Exception as exc:  # network/auth/library errors -> safe fallback, never fabricate
        return {
            "narrative": _rule_based_narrative(ctx),
            "generator": f"rule-based-fallback (LLM call failed: {exc.__class__.__name__})",
            "ai_generated": True,
            "grounded_context": json.loads(payload),
        }
