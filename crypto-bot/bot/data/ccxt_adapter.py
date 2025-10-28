"""Placeholder CCXT adapter for future multi-exchange support."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable


@dataclass(slots=True)
class CCXTAdapter:
    """Thin adapter that can be expanded to support CCXT exchanges."""

    exchange_id: str

    def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        since: int,
        limit: int = 1000,
    ) -> Iterable[Dict[str, Any]]:
        raise NotImplementedError("CCXT adapter is a future extension")


__all__ = ["CCXTAdapter"]
