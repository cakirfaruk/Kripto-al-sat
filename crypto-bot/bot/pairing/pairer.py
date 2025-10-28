"""Pairing helpers for BUY and SELL strategies."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

from bot.strategy.dsl import StrategyDefinition


@dataclass(slots=True)
class StrategyPair:
    buy: StrategyDefinition
    sell: StrategyDefinition


def candidate_pairs(buys: Iterable[StrategyDefinition], sells: Iterable[StrategyDefinition], top_k: int = 10) -> List[StrategyPair]:
    buy_list = list(buys)[:top_k]
    sell_list = list(sells)[:top_k]
    pairs = [StrategyPair(buy=b, sell=s) for b in buy_list for s in sell_list]
    return pairs


__all__ = ["StrategyPair", "candidate_pairs"]
