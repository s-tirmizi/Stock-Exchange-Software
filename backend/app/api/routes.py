"""
REST endpoints -- MASTER PROMPT #48.

All routes resolve the active provider via provider_factory (never a
hardcoded provider), so switching DATA_MODE in .env is the only thing
needed to move from demo to an authorized feed once one is configured.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.ai.research_assistant import ResearchContext, generate_narrative
from app.analytics.backtest import BacktestConfig, run_backtest
from app.analytics.ml_model import forecast_next_period
from app.analytics.technicals import bars_to_df
from app.api.serializers import to_jsonable
from app.banking.bank_scoring import DEFAULT_WEIGHTS
from app.banking.peer_analysis import build_comparison_matrix
from app.banking.sector_analysis import compute_breadth, compute_sector_performance, compute_sector_volume
from app.providers.psx_realtime import FeedNotConfiguredError, FeedUnavailableError
from app.services.aggregation import build_bank_profile
from app.services.provider_factory import get_provider_bundle

router = APIRouter(prefix="/api")


def _provider():
    return get_provider_bundle().realtime


def _historical_provider():
    return get_provider_bundle().historical


def _handle_feed_errors(fn):
    try:
        return fn()
    except (FeedNotConfiguredError, FeedUnavailableError) as exc:
        raise HTTPException(status_code=503, detail={"error": "LIVE FEED UNAVAILABLE", "message": str(exc)})
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/system/status")
def system_status():
    bundle = get_provider_bundle()
    ms = _handle_feed_errors(lambda: bundle.realtime.get_market_status())
    return to_jsonable({
        "mode": bundle.mode,
        "demo_fallback": bundle.demo_fallback,
        "market_status": ms,
    })


@router.get("/banks")
def list_banks():
    universe = _handle_feed_errors(lambda: _provider().get_bank_universe())
    return to_jsonable(universe)


@router.get("/banks/{symbol}/quote")
def get_quote(symbol: str):
    return to_jsonable(_handle_feed_errors(lambda: _provider().get_quote(symbol.upper())))


@router.get("/banks/{symbol}/orderbook")
def get_orderbook(symbol: str):
    return to_jsonable(_handle_feed_errors(lambda: _provider().get_order_book(symbol.upper())))


@router.get("/banks/{symbol}/trades")
def get_trades(symbol: str, limit: int = Query(50, le=200)):
    return to_jsonable(_handle_feed_errors(lambda: _provider().get_trades(symbol.upper(), limit=limit)))


@router.get("/banks/{symbol}/history")
def get_history(symbol: str, period: str = Query("1Y")):
    return to_jsonable(_handle_feed_errors(lambda: _provider().get_history(symbol.upper(), period=period)))


@router.get("/banks/{symbol}/technicals")
def get_technicals(symbol: str):
    profile = _handle_feed_errors(lambda: build_bank_profile(_provider(), symbol.upper()))
    return to_jsonable(profile["technicals"])


@router.get("/banks/{symbol}/fundamentals")
def get_fundamentals(symbol: str):
    return to_jsonable(_handle_feed_errors(lambda: _provider().get_fundamentals(symbol.upper())))


@router.get("/banks/{symbol}/kpis")
def get_kpis(symbol: str):
    profile = _handle_feed_errors(lambda: build_bank_profile(_provider(), symbol.upper()))
    return to_jsonable(profile["kpis"])


@router.get("/banks/{symbol}/risk")
def get_risk(symbol: str):
    profile = _handle_feed_errors(lambda: build_bank_profile(_provider(), symbol.upper()))
    return to_jsonable({"factors": profile["risk_factors"], "overall_risk_score": profile["risk_score"]})


@router.get("/banks/{symbol}/score")
def get_score(symbol: str):
    profile = _handle_feed_errors(lambda: build_bank_profile(_provider(), symbol.upper()))
    return to_jsonable({
        "score": profile["score"],
        "positive_factors": profile["positive_factors"],
        "negative_factors": profile["negative_factors"],
    })


@router.get("/banks/{symbol}/ai-research")
def get_ai_research(symbol: str):
    profile = _handle_feed_errors(lambda: build_bank_profile(_provider(), symbol.upper()))
    ctx = ResearchContext(
        symbol=symbol.upper(),
        bank_name=next((c.name for c in _provider().get_bank_universe() if c.symbol == symbol.upper()), symbol.upper()),
        as_of=str(profile["quote"].as_of) if profile["quote"].as_of else None,
        quote=to_jsonable(profile["quote"]),
        technicals=to_jsonable(profile["technicals"]) or {},
        kpis=to_jsonable(profile["kpis"]),
        valuation=to_jsonable(profile["valuation"]),
        risk={"factors": to_jsonable(profile["risk_factors"]), "overall_risk_score": profile["risk_score"]},
        score=to_jsonable(profile["score"]),
        data_status=profile["data_status"],
    )
    return generate_narrative(ctx)


@router.get("/banks/{symbol}/forecast")
def get_forecast(symbol: str):
    history = _handle_feed_errors(lambda: _provider().get_history(symbol.upper(), period="3Y"))
    return to_jsonable(forecast_next_period(history.bars))


@router.get("/banks/sector/overview")
def sector_overview():
    provider = _provider()
    universe = _handle_feed_errors(lambda: provider.get_bank_universe())
    quotes = _handle_feed_errors(lambda: provider.get_quotes([c.symbol for c in universe]))
    breadth = compute_breadth(quotes)
    performance = compute_sector_performance(quotes)
    volume = compute_sector_volume(quotes)
    ranked = sorted(quotes, key=lambda q: (q.change_pct or float("-inf")), reverse=True)
    return to_jsonable({
        "breadth": breadth,
        "sector_performance_pct": performance,
        "sector_volume": volume,
        "active_banks": len(universe),
        "top_performer": ranked[0] if ranked else None,
        "weakest_performer": ranked[-1] if ranked else None,
        "quotes": quotes,
    })


@router.get("/banks/ranking")
def ranking(weight_technical: Optional[float] = None, weight_fundamental: Optional[float] = None):
    provider = _provider()
    universe = _handle_feed_errors(lambda: provider.get_bank_universe())
    weights = dict(DEFAULT_WEIGHTS)
    if weight_technical is not None:
        weights["technical"] = weight_technical
    if weight_fundamental is not None:
        weights["fundamental"] = weight_fundamental

    rows = []
    for c in universe:
        profile = build_bank_profile(provider, c.symbol, weights)
        snap = profile["technicals"]
        rows.append({
            "symbol": c.symbol, "bank": c.name,
            "price": profile["quote"].price, "daily_pct": profile["quote"].change_pct,
            "volume": profile["quote"].volume, "market_cap": profile["quote"].market_cap,
            "rsi": snap.rsi_14 if snap else None, "volatility": snap.volatility_annualized if snap else None,
            "technical_score": profile["score"].components.technical,
            "fundamental_score": profile["score"].components.fundamental,
            "valuation_score": profile["score"].components.valuation,
            "risk_score": profile["score"].components.risk,
            "dividend_score": profile["score"].components.dividend,
            "overall_score": profile["score"].overall,
            "signal": profile["score"].label,
        })
    rows.sort(key=lambda r: (r["overall_score"] if r["overall_score"] is not None else -1), reverse=True)
    for i, r in enumerate(rows, start=1):
        r["rank"] = i
    return to_jsonable(rows)


@router.get("/banks/screener")
def screener(
    roe_min: Optional[float] = None, pb_max: Optional[float] = None, pe_max: Optional[float] = None,
    npl_max: Optional[float] = None, overall_score_min: Optional[float] = None, dividend_yield_min: Optional[float] = None,
):
    rows = ranking()  # reuse ranking rows (already dicts, jsonable)
    provider = _provider()
    universe = _handle_feed_errors(lambda: provider.get_bank_universe())
    out = []
    for c in universe:
        profile = build_bank_profile(provider, c.symbol)
        kpis, val, score = profile["kpis"], profile["valuation"], profile["score"]
        if roe_min is not None and (kpis.roe is None or kpis.roe < roe_min):
            continue
        if pb_max is not None and (val.pb is None or val.pb > pb_max):
            continue
        if pe_max is not None and (val.pe is None or val.pe > pe_max):
            continue
        if npl_max is not None and (kpis.npl_ratio is None or kpis.npl_ratio > npl_max):
            continue
        if overall_score_min is not None and (score.overall is None or score.overall < overall_score_min):
            continue
        if dividend_yield_min is not None and (val.dividend_yield is None or val.dividend_yield < dividend_yield_min):
            continue
        out.append({
            "symbol": c.symbol, "bank": c.name, "price": profile["quote"].price,
            "roe": kpis.roe, "pb": val.pb, "pe": val.pe, "npl_ratio": kpis.npl_ratio,
            "overall_score": score.overall, "dividend_yield": val.dividend_yield,
        })
    return to_jsonable(out)


@router.get("/banks/compare")
def compare(symbols: str = Query(..., description="Comma-separated symbols, 2-8")):
    syms = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    if not (2 <= len(syms) <= 8):
        raise HTTPException(status_code=400, detail="Provide between 2 and 8 symbols to compare.")
    provider = _provider()
    rows = []
    for sym in syms:
        profile = build_bank_profile(provider, sym)
        kpis, val, score, snap = profile["kpis"], profile["valuation"], profile["score"], profile["technicals"]
        rows.append({
            "symbol": sym, "price": profile["quote"].price, "market_cap": profile["quote"].market_cap,
            "pe": val.pe, "pb": val.pb, "roe": kpis.roe, "roa": kpis.roa,
            "dividend_yield": val.dividend_yield, "nim": kpis.nim, "casa_ratio": kpis.casa_ratio,
            "advances_growth": kpis.advances_growth, "deposit_growth": kpis.deposit_growth,
            "npl_ratio": kpis.npl_ratio, "npl_coverage_ratio": kpis.npl_coverage_ratio,
            "capital_adequacy_ratio": kpis.capital_adequacy_ratio,
            "technical_score": score.components.technical, "fundamental_score": score.components.fundamental,
            "overall_score": score.overall, "risk_score": score.components.risk,
        })
    return to_jsonable(build_comparison_matrix(rows))


@router.get("/banks/news")
def news(symbol: Optional[str] = None, limit: int = 50):
    return to_jsonable(_handle_feed_errors(lambda: _provider().get_announcements(symbol.upper() if symbol else None, limit=limit)))


@router.get("/banks/announcements")
def announcements(symbol: Optional[str] = None, limit: int = 50):
    return news(symbol, limit)


@router.get("/banks/{symbol}")
def get_bank(symbol: str):
    """Kept registered AFTER the more specific /banks/ranking, /banks/screener,
    /banks/compare, /banks/news, /banks/announcements, /banks/sector/overview
    routes above -- FastAPI matches routes in declaration order, and this
    single-segment catch-all would otherwise shadow those static paths."""
    symbol = symbol.upper()
    return to_jsonable(_handle_feed_errors(lambda: build_bank_profile(_provider(), symbol)))


@router.post("/backtest")
def backtest(
    universe: Optional[str] = None, start_date: str = "2023-01-01", end_date: Optional[str] = None,
    rebalance: str = "monthly", transaction_cost_bps: float = 5.0, top_n: int = 3, strategy: str = "technical",
):
    provider = _provider()
    banks = _handle_feed_errors(lambda: provider.get_bank_universe())
    syms = [s.strip().upper() for s in universe.split(",")] if universe else [c.symbol for c in banks]

    price_frames = {}
    for sym in syms:
        hist = provider.get_history(sym, period="3Y")
        df = bars_to_df(hist.bars)
        if not df.empty:
            price_frames[sym] = df[["date", "close"]]

    # Simple point-in-time technical signal: momentum computed strictly on
    # bars up to (and including) `as_of`, never using future bars.
    def signal_fn(sym, as_of):
        df = price_frames.get(sym)
        if df is None:
            return None
        window = df[df["date"] <= as_of]
        if len(window) < 25:
            return None
        return float(window["close"].iloc[-1] / window["close"].iloc[-21] - 1)

    cfg = BacktestConfig(
        universe=syms,
        start_date=datetime.fromisoformat(start_date).replace(tzinfo=timezone.utc),
        end_date=(datetime.fromisoformat(end_date) if end_date else datetime.utcnow()).replace(tzinfo=timezone.utc),
        rebalance=rebalance, transaction_cost_bps=transaction_cost_bps, top_n=top_n,
    )
    result = run_backtest(price_frames, signal_fn, cfg)
    return to_jsonable(result)
