"""Feature computation layer for strategies."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd

from bot.indicators.ta_wrapper import atr, ema, rsi, sma


@dataclass(slots=True)
class FeatureDefinition:
    type: str
    name: str
    params: Dict[str, Any]


def _ema(df: pd.DataFrame, name: str, period: int) -> pd.Series:
    return pd.Series(ema(df["close"].to_numpy(), period=period), index=df.index, name=name)


def _rsi(df: pd.DataFrame, name: str, period: int) -> pd.Series:
    return pd.Series(rsi(df["close"].to_numpy(), period=period), index=df.index, name=name)


def _sma(df: pd.DataFrame, name: str, period: int) -> pd.Series:
    return pd.Series(sma(df["close"].to_numpy(), period=period), index=df.index, name=name)


def _atr(df: pd.DataFrame, name: str, period: int) -> pd.Series:
    values = atr(df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy(), period=period)
    return pd.Series(values, index=df.index, name=name)


def _bollinger_position(df: pd.DataFrame, name: str, period: int, num_std: float = 2.0) -> pd.Series:
    close = df["close"]
    sma_series = close.rolling(period).mean()
    std = close.rolling(period).std()
    upper = sma_series + num_std * std
    lower = sma_series - num_std * std
    pos = (close - lower) / (upper - lower)
    return pos.clip(lower=-1, upper=2).rename(name)


def _donchian(df: pd.DataFrame, name: str, period: int, mode: str) -> pd.Series:
    high = df["high"].rolling(period).max()
    low = df["low"].rolling(period).min()
    if mode == "high":
        return (df["close"] > high.shift(1)).astype(int).rename(name)
    if mode == "low":
        return (df["close"] < low.shift(1)).astype(int).rename(name)
    raise ValueError("Unsupported Donchian mode")


def _obv(df: pd.DataFrame, name: str) -> pd.Series:
    direction = np.sign(df["close"].diff().fillna(0))
    obv = (direction * df["volume"]).cumsum()
    slope = obv.diff(periods=3)
    return slope.rename(name)


def _volume_zscore(df: pd.DataFrame, name: str, lookback: int = 20, z: float = 1.5) -> pd.Series:
    vol = df["volume"]
    rolling_mean = vol.rolling(lookback).mean()
    rolling_std = vol.rolling(lookback).std()
    zscore = (vol - rolling_mean) / rolling_std
    return (zscore > z).astype(int).rename(name)


def _slope(series: pd.Series, window: int = 5) -> pd.Series:
    return series.diff(window)


def _atr_norm(df: pd.DataFrame, name: str, period: int = 14) -> pd.Series:
    atr_values = _atr(df, name="_tmp_atr", period=period)
    return (atr_values / df["close"]).rename(name)


def _percentile(series: pd.Series, window: int, name: str) -> pd.Series:
    return series.rolling(window).apply(lambda x: pd.Series(x).rank(pct=True).iloc[-1]).rename(name)


def compute_feature(df: pd.DataFrame, feature: FeatureDefinition, existing: Dict[str, pd.Series]) -> pd.Series:
    ftype = feature.type.upper()
    params = feature.params
    if ftype == "EMA":
        return _ema(df, feature.name, period=int(params.get("period", 21)))
    if ftype == "SMA":
        return _sma(df, feature.name, period=int(params.get("period", 21)))
    if ftype == "RSI":
        return _rsi(df, feature.name, period=int(params.get("period", 14)))
    if ftype == "ATR":
        return _atr(df, feature.name, period=int(params.get("period", 14)))
    if ftype == "BOLLINGER_POS":
        return _bollinger_position(
            df,
            feature.name,
            period=int(params.get("period", 20)),
            num_std=float(params.get("num_std", 2.0)),
        )
    if ftype == "DONCHIAN_BREAKOUT":
        return _donchian(df, feature.name, period=int(params.get("period", 20)), mode=params.get("mode", "high"))
    if ftype == "OBV_SLOPE":
        return _obv(df, feature.name)
    if ftype == "VOL_SURGE":
        return _volume_zscore(df, feature.name, lookback=int(params.get("lookback", 20)), z=float(params.get("z", 1.5)))
    if ftype == "ATR_NORM":
        return _atr_norm(df, feature.name, period=int(params.get("period", 14)))
    if ftype == "SLOPE":
        base = existing[params["source"]]
        return _slope(base, window=int(params.get("window", 5))).rename(feature.name)
    if ftype == "PERCENTILE":
        base = existing[params["source"]]
        return _percentile(base, window=int(params.get("window", 20)), name=feature.name)
    raise ValueError(f"Unsupported feature type: {feature.type}")


def compute_features(df: pd.DataFrame, feature_defs: Iterable[Dict[str, Any]]) -> pd.DataFrame:
    """Compute all features without look-ahead."""
    existing: Dict[str, pd.Series] = {}
    for feature_dict in feature_defs:
        definition = FeatureDefinition(**feature_dict)
        series = compute_feature(df, definition, existing)
        existing[definition.name] = series
    feature_df = pd.DataFrame(existing)
    feature_df = feature_df.shift(1)  # ensure no current-candle leakage
    return feature_df


__all__ = ["FeatureDefinition", "compute_features", "compute_feature"]
