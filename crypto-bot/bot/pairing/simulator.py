"""Pairing simulator combining BUY and SELL strategies."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import pandas as pd

from bot.backtest.engine import BacktestEngine
from bot.backtest.metrics import equity_metrics
from bot.config import RuntimeConfig
from bot.pairing.pairer import StrategyPair
from bot.strategy.interpreter import StrategyInterpreter
from bot.strategy.serializer import save_strategy
from bot.utils.files import ensure_dir


@dataclass(slots=True)
class PairSimulationResult:
    pair: StrategyPair
    final_equity: float
    backtest_path: Path


def simulate_pairs(
    df: pd.DataFrame,
    pairs: Iterable[StrategyPair],
    config: RuntimeConfig,
    initial_equity: float = 1000.0,
) -> List[PairSimulationResult]:
    results: List[PairSimulationResult] = []
    engine = BacktestEngine(
        fees_bps=config.trading.fees_bps,
        slippage_bps=config.trading.slippage_bps,
        synergy_window=20,
        initial_equity=initial_equity,
    )
    artifacts_dir = ensure_dir(config.artifacts_dir / "pairs")
    for pair in pairs:
        buy_signals = StrategyInterpreter(pair.buy).evaluate(df)
        sell_signals = StrategyInterpreter(pair.sell).evaluate(df)
        backtest = engine.run(df, buy_signals.buy, sell_signals.sell)
        metrics = equity_metrics(backtest.equity_curve)
        path = artifacts_dir / f"{pair.buy.name}_{pair.sell.name}_trades.csv"
        backtest.trades.to_csv(path, index=False)
        results.append(PairSimulationResult(pair=pair, final_equity=metrics.final_equity, backtest_path=path))
    results.sort(key=lambda r: r.final_equity, reverse=True)
    if results:
        best = results[0]
        best_dir = ensure_dir(config.artifacts_dir / "best_pair")
        save_strategy(best.pair.buy, best_dir / "buy_strategy.json")
        save_strategy(best.pair.sell, best_dir / "sell_strategy.json")
        ensure_dir(best_dir)
    return results


__all__ = ["simulate_pairs", "PairSimulationResult"]
