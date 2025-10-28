"""Local caching utilities for market data."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from bot.utils.files import ensure_dir


def cache_path(data_dir: Path, symbol: str, interval: str) -> Path:
    return ensure_dir(data_dir) / f"{symbol}_{interval}.parquet"


def load_cached(data_dir: Path, symbol: str, interval: str) -> Optional[pd.DataFrame]:
    path = cache_path(data_dir, symbol, interval)
    if not path.exists():
        return None
    return pd.read_parquet(path)


def save_cache(df: pd.DataFrame, data_dir: Path, symbol: str, interval: str) -> Path:
    path = cache_path(data_dir, symbol, interval)
    ensure_dir(path.parent)
    df.to_parquet(path)
    return path


__all__ = ["load_cached", "save_cache", "cache_path"]
