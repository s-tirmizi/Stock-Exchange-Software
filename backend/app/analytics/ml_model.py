"""
Bank price-direction model -- MASTER PROMPT #36/#37.

Deliberately does NOT output a point price target ("HBL will reach Rs 500").
It outputs: model direction, a forecast range (from residual distribution),
a probability/confidence figure, and validation metrics (MAE, RMSE,
directional accuracy) from proper walk-forward time-series validation --
never a random shuffle/k-fold on price series (that would leak future
information into training, MASTER PROMPT #36).

A naive persistence benchmark ("tomorrow == today") is always computed
alongside the model; if the model does not beat it on directional
accuracy, `beats_benchmark` is False and the API/UI must label the model
as such (MASTER PROMPT #37) rather than market it as a working prediction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from app.analytics.technicals import atr, bars_to_df, ema, macd, rsi, sma, stochastic


FEATURE_COLUMNS = [
    "rsi_14", "macd_hist", "sma20_gap", "sma50_gap", "stoch_k",
    "atr_pct", "rel_volume", "return_1d", "return_5d", "return_20d",
]


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    close = df["close"]
    feats = pd.DataFrame(index=df.index)
    feats["rsi_14"] = rsi(close)
    _, _, hist = macd(close)
    feats["macd_hist"] = hist
    feats["sma20_gap"] = (close - sma(close, 20)) / close
    feats["sma50_gap"] = (close - sma(close, 50)) / close
    k, _ = stochastic(df)
    feats["stoch_k"] = k
    feats["atr_pct"] = atr(df) / close
    feats["rel_volume"] = df["volume"] / df["volume"].rolling(20).mean()
    feats["return_1d"] = close.pct_change(1)
    feats["return_5d"] = close.pct_change(5)
    feats["return_20d"] = close.pct_change(20)
    # target: next-day return
    feats["target"] = close.pct_change().shift(-1)
    return feats


@dataclass
class WalkForwardResult:
    mae: Optional[float]
    rmse: Optional[float]
    directional_accuracy: Optional[float]
    benchmark_directional_accuracy: Optional[float]
    beats_benchmark: Optional[bool]
    n_folds: int
    feature_importance: dict = field(default_factory=dict)


@dataclass
class ForecastResult:
    direction: str  # "UP" | "DOWN" | "FLAT" | "INSUFFICIENT_DATA"
    forecast_low_pct: Optional[float]
    forecast_high_pct: Optional[float]
    confidence: Optional[float]  # 0-1, derived from historical hit rate, not a guarantee
    validation: Optional[WalkForwardResult]
    model_name: str = "RandomForest (next-day return, walk-forward validated)"


def walk_forward_validate(feats: pd.DataFrame, n_splits: int = 5, min_train: int = 120) -> Optional[WalkForwardResult]:
    """Expanding-window walk-forward validation -- never shuffles time order."""
    data = feats.dropna()
    if len(data) < min_train + n_splits * 10:
        return None

    X = data[FEATURE_COLUMNS].values
    y = data["target"].values
    n = len(data)
    fold_size = (n - min_train) // n_splits
    if fold_size < 5:
        return None

    errors, correct_dir, correct_dir_bench = [], [], []
    importances = []

    for i in range(n_splits):
        train_end = min_train + i * fold_size
        test_end = min(train_end + fold_size, n)
        if test_end <= train_end:
            continue
        X_train, y_train = X[:train_end], y[:train_end]
        X_test, y_test = X[train_end:test_end], y[train_end:test_end]
        if len(X_train) < 30 or len(X_test) == 0:
            continue

        model = RandomForestRegressor(n_estimators=200, max_depth=6, random_state=42, n_jobs=-1)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        errors.extend(np.abs(preds - y_test))
        correct_dir.extend((np.sign(preds) == np.sign(y_test)).tolist())
        # naive persistence benchmark: predict 0 change (flat) is a weak
        # baseline; a stronger one is "same sign as previous day's return"
        prev_return = data["return_1d"].values[train_end:test_end]
        correct_dir_bench.extend((np.sign(prev_return) == np.sign(y_test)).tolist())
        importances.append(model.feature_importances_)

    if not errors:
        return None

    mae = float(np.mean(errors))
    rmse = float(np.sqrt(np.mean(np.square(errors))))
    dir_acc = float(np.mean(correct_dir))
    bench_acc = float(np.mean(correct_dir_bench)) if correct_dir_bench else None

    avg_importance = np.mean(importances, axis=0) if importances else np.zeros(len(FEATURE_COLUMNS))
    importance_dict = {name: round(float(val), 4) for name, val in zip(FEATURE_COLUMNS, avg_importance)}

    return WalkForwardResult(
        mae=round(mae, 5), rmse=round(rmse, 5), directional_accuracy=round(dir_acc, 3),
        benchmark_directional_accuracy=round(bench_acc, 3) if bench_acc is not None else None,
        beats_benchmark=(dir_acc > bench_acc) if bench_acc is not None else None,
        n_folds=len(importances), feature_importance=importance_dict,
    )


def forecast_next_period(bars: list) -> ForecastResult:
    df = bars_to_df(bars)
    if df.empty or len(df) < 150:
        return ForecastResult(direction="INSUFFICIENT_DATA", forecast_low_pct=None, forecast_high_pct=None,
                               confidence=None, validation=None)

    feats = _build_features(df)
    validation = walk_forward_validate(feats)

    train_data = feats.dropna()
    if train_data.empty:
        return ForecastResult(direction="INSUFFICIENT_DATA", forecast_low_pct=None, forecast_high_pct=None,
                               confidence=None, validation=validation)

    model = RandomForestRegressor(n_estimators=300, max_depth=6, random_state=42, n_jobs=-1)
    model.fit(train_data[FEATURE_COLUMNS].values, train_data["target"].values)

    latest_row = feats[FEATURE_COLUMNS].iloc[[-1]]
    if latest_row.isna().any(axis=None):
        return ForecastResult(direction="INSUFFICIENT_DATA", forecast_low_pct=None, forecast_high_pct=None,
                               confidence=None, validation=validation)

    # ensemble spread across trees gives a data-driven forecast range
    tree_preds = np.array([est.predict(latest_row.values)[0] for est in model.estimators_])
    point = float(tree_preds.mean())
    low, high = float(np.percentile(tree_preds, 10)), float(np.percentile(tree_preds, 90))

    direction = "UP" if point > 0.002 else "DOWN" if point < -0.002 else "FLAT"
    confidence = None
    if validation and validation.directional_accuracy is not None:
        confidence = round(validation.directional_accuracy, 3)

    return ForecastResult(
        direction=direction,
        forecast_low_pct=round(low * 100, 2),
        forecast_high_pct=round(high * 100, 2),
        confidence=confidence,
        validation=validation,
    )
