"""Backtest metrics including custom success scoring."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd

from bot.utils.math import annualize_return


@dataclass(slots=True)
class PerformanceMetrics:
    final_equity: float
    cagr: float
    max_drawdown: float
    sharpe: float
    trades: int


def equity_metrics(equity_curve: pd.Series, periods_per_year: int = 365) -> PerformanceMetrics:
    if equity_curve.empty:
        return PerformanceMetrics(final_equity=0.0, cagr=0.0, max_drawdown=0.0, sharpe=0.0, trades=0)
    returns = equity_curve.pct_change().fillna(0)
    cumulative = equity_curve.iloc[-1]
    cagr = annualize_return(returns.mean(), periods_per_year=periods_per_year)
    running_max = equity_curve.cummax()
    drawdown = (equity_curve - running_max) / running_max
    max_drawdown = float(drawdown.min())
    sharpe = float(np.sqrt(periods_per_year) * returns.mean() / (returns.std() + 1e-9))
    return PerformanceMetrics(
        final_equity=float(cumulative),
        cagr=float(cagr),
        max_drawdown=max_drawdown,
        sharpe=sharpe,
        trades=len(returns[returns != 0]),
    )


__all__ = ["PerformanceMetrics", "equity_metrics"]
