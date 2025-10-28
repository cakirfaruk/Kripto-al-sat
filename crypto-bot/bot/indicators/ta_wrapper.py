"""TA-Lib wrapper with graceful fallbacks."""
from __future__ import annotations

from typing import Callable, Dict

import numpy as np

try:  # pragma: no cover - optional dependency
    import talib  # type: ignore
except Exception:  # pragma: no cover
    talib = None


def ema(values: np.ndarray, period: int) -> np.ndarray:
    if talib:
        return talib.EMA(values, timeperiod=period)
    alpha = 2 / (period + 1)
    result = np.empty_like(values, dtype=float)
    result[:] = np.nan
    if len(values) == 0:
        return result
    result[0] = values[0]
    for i in range(1, len(values)):
        result[i] = alpha * values[i] + (1 - alpha) * result[i - 1]
    return result


def sma(values: np.ndarray, period: int) -> np.ndarray:
    if talib:
        return talib.SMA(values, timeperiod=period)
    kernel = np.ones(period) / period
    return np.convolve(values, kernel, mode="full")[: len(values)]


def rsi(values: np.ndarray, period: int) -> np.ndarray:
    if talib:
        return talib.RSI(values, timeperiod=period)
    diff = np.diff(values, prepend=values[0])
    up = np.where(diff > 0, diff, 0)
    down = np.where(diff < 0, -diff, 0)
    roll_up = ema(up, period)
    roll_down = ema(down, period)
    rs = roll_up / np.where(roll_down == 0, np.nan, roll_down)
    return 100 - (100 / (1 + rs))


def atr(high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int) -> np.ndarray:
    if talib:
        return talib.ATR(high, low, close, timeperiod=period)
    tr = np.maximum.reduce([
        high - low,
        np.abs(high - np.roll(close, 1)),
        np.abs(low - np.roll(close, 1)),
    ])
    tr[0] = high[0] - low[0]
    return ema(tr, period)


__all__ = ["ema", "sma", "rsi", "atr", "talib"]
