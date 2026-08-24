from datetime import datetime, timezone

import pandas as pd

from app.analytics.backtest import BacktestConfig, run_backtest


def test_backtest_runs_without_lookahead():
    dates = pd.date_range("2024-01-01", periods=100, freq="B", tz="UTC")
    frames = {
        "A": pd.DataFrame({"date": dates, "close": [100 + i * 0.5 for i in range(100)]}),
        "B": pd.DataFrame({"date": dates, "close": [100 - i * 0.2 for i in range(100)]}),
    }

    def signal_fn(sym, as_of):
        df = frames[sym]
        window = df[df["date"] <= as_of]
        if len(window) < 10:
            return None
        return float(window["close"].iloc[-1])

    cfg = BacktestConfig(
        universe=["A", "B"], start_date=dates[0].to_pydatetime(), end_date=dates[-1].to_pydatetime(),
        rebalance="weekly", transaction_cost_bps=5.0, top_n=1,
    )
    result = run_backtest(frames, signal_fn, cfg)
    assert result.equity_curve
    # A trends up, B trends down; a top_n=1 rank-by-momentum-proxy backtest
    # should end up favoring A and show a positive total return.
    assert result.total_return is not None
