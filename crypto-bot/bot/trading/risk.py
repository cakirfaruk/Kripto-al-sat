"""Risk management helpers."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RiskConfig:
    max_drawdown_pct: float
    max_positions: int


def circuit_breaker(equity_curve: float, peak_equity: float, max_drawdown_pct: float) -> bool:
    if peak_equity == 0:
        return False
    drawdown_pct = (peak_equity - equity_curve) / peak_equity * 100
    return drawdown_pct >= max_drawdown_pct


__all__ = ["RiskConfig", "circuit_breaker"]
