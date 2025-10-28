"""Position sizing utilities respecting exchange filters."""
from __future__ import annotations

from decimal import Decimal

from bot.utils.exchange_filters import ExchangeFilters, OrderRequest, validate_order


def compute_order(
    price: float,
    equity: float,
    config_qty_pct: float,
    filters: ExchangeFilters,
) -> OrderRequest:
    qty = equity * (config_qty_pct / 100) / price
    request = OrderRequest(price=price, quantity=qty, balance=equity)
    validation = validate_order(request, filters)
    if not validation.is_valid:
        raise ValueError(f"Order invalid: {validation.reason}")
    return request


__all__ = ["compute_order"]
