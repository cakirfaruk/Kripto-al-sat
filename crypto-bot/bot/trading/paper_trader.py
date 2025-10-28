"""Paper trading entry point."""
from __future__ import annotations

from pathlib import Path

from bot.trading.runtime import TradingRuntime
from bot.utils.logging import configure_logging


def run(strategy_path: str = "artifacts/best_pair/buy_strategy.json") -> None:
    runtime = TradingRuntime()
    configure_logging(runtime.config.log_level, runtime.config.runs_dir)
    if not Path(strategy_path).exists():
        raise FileNotFoundError(f"Strategy not found at {strategy_path}")
    interpreter = runtime.load_strategy(strategy_path)
    df = runtime.fetch_recent(lookback_hours=200)
    runtime.evaluate(interpreter, df)


__all__ = ["run"]
