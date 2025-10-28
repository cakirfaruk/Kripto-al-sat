"""Strategy serialization helpers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from bot.strategy.dsl import StrategyDefinition


def save_strategy(definition: StrategyDefinition, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "name": definition.name,
        "features": definition.features,
        "buy_rule": definition.buy_rule,
        "sell_rule": definition.sell_rule,
        "filters": definition.filters,
    }
    path.write_text(json.dumps(payload, indent=2))
    return path


def load_strategy(path: Path) -> StrategyDefinition:
    data: Dict[str, object] = json.loads(path.read_text())
    return StrategyDefinition(**data)


__all__ = ["save_strategy", "load_strategy"]
