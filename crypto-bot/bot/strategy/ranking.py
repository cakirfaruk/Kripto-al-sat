"""Strategy ranking helpers for BUY and SELL algorithms."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(slots=True)
class RankedStrategy:
    name: str
    score: float
    metrics: Dict[str, float]
    definition_path: str


def rank_buy_strategies(
    evaluations: Dict[str, Dict[str, float]],
    weight_count: float = 0.4,
    weight_uplift: float = 0.6,
) -> List[RankedStrategy]:
    ranked: List[RankedStrategy] = []
    for name, metrics in evaluations.items():
        score = weight_count * metrics.get("signal_count", 0.0) + weight_uplift * metrics.get("average_uplift", 0.0)
        ranked.append(RankedStrategy(name=name, score=score, metrics=metrics, definition_path=metrics.get("path", "")))
    ranked.sort(key=lambda x: x.score, reverse=True)
    return ranked


def rank_sell_strategies(
    evaluations: Dict[str, Dict[str, float]],
    weight_count: float = 0.5,
    weight_success: float = 0.5,
) -> List[RankedStrategy]:
    ranked: List[RankedStrategy] = []
    for name, metrics in evaluations.items():
        score = weight_count * metrics.get("signal_count", 0.0) + weight_success * metrics.get("success_rate", 0.0)
        ranked.append(RankedStrategy(name=name, score=score, metrics=metrics, definition_path=metrics.get("path", "")))
    ranked.sort(key=lambda x: x.score, reverse=True)
    return ranked


__all__ = ["rank_buy_strategies", "rank_sell_strategies", "RankedStrategy"]
