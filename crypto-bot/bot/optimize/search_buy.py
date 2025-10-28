"""Optimization loop for BUY strategies."""
from __future__ import annotations

import random
from pathlib import Path
from typing import Dict, Iterable, List

import pandas as pd

from bot.backtest.artifacts import save_artifact
from bot.config import RuntimeConfig
from bot.optimize.genetic import mutate_strategy
from bot.optimize.self_reflection import build_lab_notebook
from bot.strategy.dsl import StrategyDefinition
from bot.strategy.evaluator_buy import BuyEvaluator
from bot.strategy.interpreter import StrategyInterpreter
from bot.strategy.ranking import rank_buy_strategies
from bot.strategy.serializer import save_strategy
from bot.utils.files import ensure_dir


def _evaluate_strategy(df: pd.DataFrame, strategy: StrategyDefinition) -> Dict[str, float]:
    interpreter = StrategyInterpreter(strategy)
    signals = interpreter.evaluate(df)
    evaluator = BuyEvaluator()
    evaluation = evaluator.evaluate(df, signals.buy)
    metrics = {
        "signal_count": float(evaluation.signal_count),
        "average_uplift": float(evaluation.average_uplift),
        "success_rate": float(evaluation.success_rate),
        "path": strategy.name,
    }
    if evaluation.signal_count < 1:
        metrics["penalized"] = 1.0
    return metrics


def optimize_buy(
    df: pd.DataFrame,
    seeds: Iterable[StrategyDefinition],
    config: RuntimeConfig,
    generations: int = 2,
    population: int = 10,
    random_seed: int = 42,
) -> Path:
    rnd = random.Random(random_seed)
    run_dir = ensure_dir(config.runs_dir / "latest_buy")
    metrics_store: Dict[str, Dict[str, float]] = {}
    seed_list = list(seeds)
    top_strategies: List[StrategyDefinition] = []

    for strategy in seed_list:
        metrics_store[strategy.name] = _evaluate_strategy(df, strategy)
        top_strategies.append(strategy)

    for _ in range(generations):
        candidates: List[StrategyDefinition] = []
        for strategy in top_strategies:
            for _ in range(max(1, population // max(1, len(top_strategies)))):
                mutated = mutate_strategy(strategy, seed=rnd.randint(0, 10_000))
                candidates.append(mutated)
        for candidate in candidates:
            metrics_store[candidate.name] = _evaluate_strategy(df, candidate)
        ranking = rank_buy_strategies(metrics_store)
        name_to_strategy = {s.name: s for s in seed_list + candidates + top_strategies}
        top_strategies = [name_to_strategy[name] for name in [r.name for r in ranking[:10]] if name in name_to_strategy]

    results = {name: metrics for name, metrics in metrics_store.items()}
    save_artifact(results, run_dir / "metrics.json")
    ranking = rank_buy_strategies(metrics_store)
    top_payload = [metrics_store[entry.name] for entry in ranking[:10]]
    save_artifact(top_payload, run_dir / "top_buy.json")

    if top_strategies:
        save_strategy(top_strategies[0], ensure_dir(config.artifacts_dir) / "best_buy.json")

    buy_details = pd.DataFrame()
    sell_details = pd.DataFrame()
    build_lab_notebook(run_dir, buy_details, sell_details, {"generations": generations})
    return run_dir


__all__ = ["optimize_buy"]
