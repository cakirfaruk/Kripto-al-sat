"""Shared runtime utilities for live and paper trading."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import pandas as pd

from bot.config import RuntimeConfig, load_config
from bot.data.fetch import fetch_market_data
from bot.strategy.serializer import load_strategy
from bot.strategy.interpreter import StrategyInterpreter
from bot.utils.logging import get_logger


logger = get_logger(__name__)


@dataclass(slots=True)
class TradingState:
    last_timestamp: Optional[pd.Timestamp] = None
    open_positions: int = 0


class TradingRuntime:
    def __init__(self, config: Optional[RuntimeConfig] = None) -> None:
        self.config = config or load_config()
        self.state = TradingState()

    def load_strategy(self, path: str) -> StrategyInterpreter:
        definition = load_strategy(Path(path))
        return StrategyInterpreter(definition)

    def fetch_recent(self, lookback_hours: int = 100) -> pd.DataFrame:
        days = max(1, lookback_hours // 24)
        df = fetch_market_data(self.config, days=days)
        return df.tail(lookback_hours)

    def evaluate(self, interpreter: StrategyInterpreter, df: pd.DataFrame) -> None:
        signals = interpreter.evaluate(df)
        latest_time = df.index[-1]
        buy_signal = bool(signals.buy.iloc[-1])
        sell_signal = bool(signals.sell.iloc[-1])
        logger.info("runtime.signals", timestamp=str(latest_time), buy=buy_signal, sell=sell_signal)


__all__ = ["TradingRuntime", "TradingState"]
