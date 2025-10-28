"""Binance exchange filter helpers."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN, ROUND_UP, getcontext
from typing import Optional

from bot.utils.logging import get_logger

getcontext().prec = 28


logger = get_logger(__name__)


@dataclass(slots=True)
class ExchangeFilters:
    tick_size: Decimal
    step_size: Decimal
    min_qty: Decimal
    min_notional: Decimal
    auto_bump_to_min_notional: bool = False

    @classmethod
    def from_api(cls, filters: dict, auto_bump: bool = False) -> "ExchangeFilters":
        lot = next(f for f in filters if f["filterType"] in {"LOT_SIZE", "MARKET_LOT_SIZE"})
        price = next(f for f in filters if f["filterType"] == "PRICE_FILTER")
        notional = next(f for f in filters if f["filterType"] == "MIN_NOTIONAL")
        return cls(
            tick_size=Decimal(price["tickSize"]),
            step_size=Decimal(lot["stepSize"]),
            min_qty=Decimal(lot["minQty"]),
            min_notional=Decimal(notional["minNotional"]),
            auto_bump_to_min_notional=auto_bump,
        )


def _to_decimal(value: float | Decimal) -> Decimal:
    return value if isinstance(value, Decimal) else Decimal(str(value))


def _floor_to_step(value: Decimal, step: Decimal) -> Decimal:
    """Round *down* to the nearest valid step size."""
    if step == 0:
        return value
    return (value / step).to_integral_value(rounding=ROUND_DOWN) * step


def quantize_price(price: float | Decimal, tick_size: Decimal) -> Decimal:
    """Round price down to the nearest tick size."""
    price_dec = _to_decimal(price)
    return _floor_to_step(price_dec, tick_size)


def quantize_qty(qty: float | Decimal, step_size: Decimal) -> Decimal:
    """Round quantity down to the nearest step size."""
    qty_dec = _to_decimal(qty)
    return _floor_to_step(qty_dec, step_size)


def _ceil_to_step(value: Decimal, step: Decimal) -> Decimal:
    """Round *up* to the nearest valid step."""
    return (value / step).to_integral_value(rounding=ROUND_UP) * step


@dataclass(slots=True)
class OrderRequest:
    price: float
    quantity: float
    balance: Optional[float] = None
    symbol: Optional[str] = None


@dataclass(slots=True)
class OrderValidation:
    price: Decimal
    quantity: Decimal
    notional: Decimal
    is_valid: bool
    reason: Optional[str] = None
    adjusted: bool = False


class ExchangeFilterError(Exception):
    """Raised when an order cannot satisfy exchange filters."""


def validate_order(request: OrderRequest, filters: ExchangeFilters) -> OrderValidation:
    """Validate and possibly adjust an order request before submission."""

    original_qty = _to_decimal(request.quantity)
    price = quantize_price(request.price, filters.tick_size)
    qty = quantize_qty(original_qty, filters.step_size)
    notional = price * qty
    adjusted = qty != original_qty

    if qty < filters.min_qty:
        logger.info(
            "filters.reject",
            symbol=request.symbol,
            reason="qty_below_min",
            requested_qty=str(original_qty),
            adjusted_qty=str(qty),
        )
        return OrderValidation(price=price, quantity=qty, notional=notional, is_valid=False, reason="qty_below_min")

    if notional < filters.min_notional:
        if filters.auto_bump_to_min_notional:
            required_qty = filters.min_notional / price
            bumped_qty = _ceil_to_step(required_qty, filters.step_size)
            if bumped_qty < filters.min_qty:
                bumped_qty = filters.min_qty
            bumped_qty = quantize_qty(bumped_qty, filters.step_size)
            bumped_notional = price * bumped_qty
            if bumped_notional >= filters.min_notional:
                qty = bumped_qty
                notional = bumped_notional
                adjusted = True
            else:
                logger.info(
                    "filters.reject",
                    symbol=request.symbol,
                    reason="cannot_meet_min_notional",
                    price=str(price),
                    requested_qty=str(original_qty),
                    adjusted_qty=str(bumped_qty),
                    min_notional=str(filters.min_notional),
                )
                return OrderValidation(
                    price=price,
                    quantity=bumped_qty,
                    notional=bumped_notional,
                    is_valid=False,
                    reason="cannot_meet_min_notional",
                    adjusted=True,
                )
        else:
            logger.info(
                "filters.reject",
                symbol=request.symbol,
                reason="notional_below_min",
                price=str(price),
                requested_qty=str(original_qty),
                adjusted_qty=str(qty),
                min_notional=str(filters.min_notional),
            )
            return OrderValidation(
                price=price,
                quantity=qty,
                notional=notional,
                is_valid=False,
                reason="notional_below_min",
                adjusted=adjusted,
            )

    if request.balance is not None:
        balance_dec = _to_decimal(request.balance)
        if notional > balance_dec:
            logger.info(
                "filters.reject",
                symbol=request.symbol,
                reason="insufficient_funds",
                price=str(price),
                requested_qty=str(original_qty),
                adjusted_qty=str(qty),
                balance=str(balance_dec),
                notional=str(notional),
            )
            return OrderValidation(
                price=price,
                quantity=qty,
                notional=notional,
                is_valid=False,
                reason="insufficient_funds",
                adjusted=adjusted,
            )

    logger.info(
        "filters.accept",
        symbol=request.symbol,
        price=str(price),
        quantity=str(qty),
        notional=str(notional),
        adjusted=adjusted,
    )
    return OrderValidation(price=price, quantity=qty, notional=notional, is_valid=True, adjusted=adjusted)


__all__ = [
    "ExchangeFilters",
    "OrderRequest",
    "OrderValidation",
    "ExchangeFilterError",
    "quantize_price",
    "quantize_qty",
    "validate_order",
]
