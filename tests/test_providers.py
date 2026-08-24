from app.providers.base import DataStatus
from app.providers.demo import BANK_UNIVERSE, DemoProvider


def test_universe_has_eight_banks():
    p = DemoProvider()
    universe = p.get_bank_universe()
    assert len(universe) == 8
    symbols = {c.symbol for c in universe}
    assert symbols == {"HBL", "MEBL", "UBL", "MCB", "BAHL", "NBP", "BOP", "BAFL"}


def test_quote_is_tagged_demo():
    p = DemoProvider()
    q = p.get_quote("HBL")
    assert q.status == DataStatus.DEMO
    assert q.price is not None
    assert q.as_of is not None


def test_unknown_symbol_raises():
    p = DemoProvider()
    try:
        p.get_quote("NOTABANK")
        assert False, "should have raised"
    except ValueError:
        pass


def test_order_book_spread_and_imbalance():
    p = DemoProvider()
    book = p.get_order_book("MEBL")
    assert book.best_bid < book.best_ask
    assert book.spread > 0
    assert -1 <= book.imbalance <= 1


def test_history_returns_bars_in_order():
    p = DemoProvider()
    hist = p.get_history("HBL", period="1Y")
    assert len(hist.bars) > 100
    dates = [b.date for b in hist.bars]
    assert dates == sorted(dates)


def test_psx_realtime_provider_not_configured_by_default():
    from app.providers.psx_realtime import FeedNotConfiguredError, PSXRealtimeProvider
    p = PSXRealtimeProvider()
    assert p.is_configured() is False
    try:
        p.get_quote("HBL")
        assert False, "should raise when unconfigured"
    except FeedNotConfiguredError:
        pass
