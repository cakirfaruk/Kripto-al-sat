"""Data fetching CLI helpers."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

from bot.config import RuntimeConfig
from bot.data.binance_client import BinanceClient
from bot.data.cache import load_cached, save_cache
from bot.utils.logging import get_logger


logger = get_logger(__name__)


def fetch_market_data(
    config: RuntimeConfig,
    symbol: Optional[str] = None,
    interval: Optional[str] = None,
    days: Optional[int] = None,
    end: Optional[datetime] = None,
    force_refresh: bool = False,
) -> pd.DataFrame:
    """Fetch market data, using cache when possible."""
    sym = symbol or config.data.symbol
    interv = interval or config.data.interval
    lookback_days = days or config.data.days
    cached = None if force_refresh else load_cached(config.data.data_dir, sym, interv)
    if cached is not None and not cached.empty:
        logger.info("data.cache.hit", symbol=sym, interval=interv, rows=len(cached))
        return cached

    client = BinanceClient(use_connector=config.use_connector)
    df = client.fetch_historical(symbol=sym, interval=interv, days=lookback_days, end=end)
    path = save_cache(df, config.data.data_dir, sym, interv)
    logger.info("data.cache.write", path=str(path), rows=len(df))
    return df


__all__ = ["fetch_market_data"]
