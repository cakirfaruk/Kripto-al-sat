"""Placeholder Bayesian tuner."""
from __future__ import annotations

from typing import Iterable

from bot.strategy.dsl import StrategyDefinition


def bayesian_tune(strategies: Iterable[StrategyDefinition]) -> Iterable[StrategyDefinition]:
    """Identity mapping placeholder for future Bayesian optimisation."""
    return list(strategies)


__all__ = ["bayesian_tune"]
