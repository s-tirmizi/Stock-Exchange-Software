from app.analytics.technicals import compute_technical_snapshot, technical_score_from_snapshot
from app.providers.demo import DemoProvider


def test_technical_snapshot_computes_all_indicators():
    p = DemoProvider()
    hist = p.get_history("UBL", period="1Y")
    snap = compute_technical_snapshot(hist.bars)
    assert snap is not None
    assert snap.rsi_14 is not None
    assert 0 <= snap.rsi_14 <= 100
    assert snap.sma20 is not None
    assert snap.macd is not None


def test_technical_score_in_range():
    p = DemoProvider()
    hist = p.get_history("BAFL", period="1Y")
    snap = compute_technical_snapshot(hist.bars)
    score = technical_score_from_snapshot(snap)
    assert score is None or 0 <= score <= 100


def test_insufficient_bars_returns_none():
    assert compute_technical_snapshot([]) is None
