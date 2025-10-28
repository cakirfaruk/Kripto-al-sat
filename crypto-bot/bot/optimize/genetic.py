"""Simplified genetic search utilities."""
from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Iterable, List

from bot.strategy.dsl import StrategyDefinition


MUTATION_FACTORS = [0.95, 0.9, 1.05, 1.1]
PERIOD_POOL = [5, 9, 14, 21, 34, 55, 89, 144]


@dataclass(slots=True)
class MutationConfig:
    threshold_factors: List[float] = None  # type: ignore[assignment]
    period_pool: List[int] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.threshold_factors is None:
            self.threshold_factors = MUTATION_FACTORS
        if self.period_pool is None:
            self.period_pool = PERIOD_POOL


def mutate_rule(rule: str, rnd: random.Random) -> str:
    pattern = re.compile(r"(?<![A-Za-z0-9_])(-?\d+\.?\d*)")

    def repl(match: re.Match[str]) -> str:
        value = float(match.group(0))
        factor = rnd.choice(MUTATION_FACTORS)
        mutated = value * factor
        return f"{mutated:.4f}"

    return pattern.sub(repl, rule, count=1)


def mutate_features(features: List[dict], rnd: random.Random) -> List[dict]:
    mutated = []
    for feature in features:
        updated = dict(feature)
        params = dict(updated.get("params", {}))
        if "period" in params:
            params["period"] = rnd.choice(PERIOD_POOL)
        updated["params"] = params
        mutated.append(updated)
    return mutated


def mutate_strategy(definition: StrategyDefinition, seed: int) -> StrategyDefinition:
    rnd = random.Random(seed)
    buy_rule = mutate_rule(definition.buy_rule, rnd)
    sell_rule = mutate_rule(definition.sell_rule, rnd)
    features = mutate_features(definition.features, rnd)
    name = f"{definition.name}_mut_{seed}"
    return StrategyDefinition(name=name, features=features, buy_rule=buy_rule, sell_rule=sell_rule, filters=definition.filters)


__all__ = ["mutate_strategy", "MutationConfig"]
