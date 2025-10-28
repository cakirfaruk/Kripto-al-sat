"""Walk-forward validation helpers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Tuple

import pandas as pd


@dataclass(slots=True)
class WalkForwardWindow:
    train: pd.DataFrame
    validate: pd.DataFrame


def walk_forward(df: pd.DataFrame, train_size: int, validate_size: int) -> Iterator[WalkForwardWindow]:
    start = 0
    total = len(df)
    while start + train_size + validate_size <= total:
        train = df.iloc[start : start + train_size]
        validate = df.iloc[start + train_size : start + train_size + validate_size]
        yield WalkForwardWindow(train=train, validate=validate)
        start += validate_size


__all__ = ["walk_forward", "WalkForwardWindow"]
