"""Helper utilities for working with strategy rules and seeds."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List

import json

from bot.strategy.dsl import StrategyDefinition


def load_seeds(path: Path) -> List[StrategyDefinition]:
    seeds: List[StrategyDefinition] = []
    for json_path in sorted(path.glob("*.json")):
        data: Dict[str, object] = json.loads(json_path.read_text())
        seeds.append(StrategyDefinition(**data))
    return seeds


__all__ = ["load_seeds"]
