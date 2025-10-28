"""Mathematical helpers used across the project."""
from __future__ import annotations

import math
from typing import Iterable

import numpy as np


def geometric_mean(values: Iterable[float]) -> float:
    """Compute geometric mean with stability guards."""
    arr = np.asarray(list(values), dtype=float)
    arr = arr[arr > 0]
    if arr.size == 0:
        return math.nan
    return float(np.exp(np.mean(np.log(arr))))


def annualize_return(daily_return: float, periods_per_year: int = 365) -> float:
    """Annualize a period return."""
    return (1 + daily_return) ** periods_per_year - 1


__all__ = ["geometric_mean", "annualize_return"]
