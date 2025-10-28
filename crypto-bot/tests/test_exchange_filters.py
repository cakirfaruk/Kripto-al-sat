from __future__ import annotations

from decimal import Decimal

from bot.utils.exchange_filters import (
    ExchangeFilters,
    OrderRequest,
    quantize_price,
    quantize_qty,
    validate_order,
)


TEST_FILTERS = ExchangeFilters(
    tick_size=Decimal("0.10"),
    step_size=Decimal("0.001"),
    min_qty=Decimal("0.010"),
    min_notional=Decimal("10.00"),
    auto_bump_to_min_notional=False,
)


def test_quantize_rounds_down():
    price = quantize_price(100.037, TEST_FILTERS.tick_size)
    qty = quantize_qty(0.0095, TEST_FILTERS.step_size)
    assert price == Decimal("100.0")
    assert qty == Decimal("0.009")


def test_validate_order_min_notional():
    request = OrderRequest(price=100.099, quantity=0.0104, balance=1000, symbol="TESTUSDT")
    result = validate_order(request, TEST_FILTERS)
    assert not result.is_valid
    assert result.reason == "notional_below_min"


def test_validate_order_success():
    request = OrderRequest(price=100.99, quantity=0.1207, balance=1000, symbol="TESTUSDT")
    result = validate_order(request, TEST_FILTERS)
    assert result.is_valid


def test_auto_bump_to_min_notional():
    filters = ExchangeFilters(
        tick_size=Decimal("0.10"),
        step_size=Decimal("0.001"),
        min_qty=Decimal("0.010"),
        min_notional=Decimal("10.00"),
        auto_bump_to_min_notional=True,
    )
    request = OrderRequest(price=10.01, quantity=0.9999, balance=20, symbol="TESTUSDT")
    result = validate_order(request, filters)
    assert result.is_valid
    assert result.quantity == Decimal("1.000")
    assert result.notional == Decimal("10.00")
    assert result.adjusted


def test_reject_insufficient_balance():
    request = OrderRequest(price=100.0, quantity=0.2, balance=10, symbol="TESTUSDT")
    result = validate_order(request, TEST_FILTERS)
    assert not result.is_valid
    assert result.reason == "insufficient_funds"
