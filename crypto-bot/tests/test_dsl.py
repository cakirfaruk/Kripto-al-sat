from __future__ import annotations

import pandas as pd

from bot.strategy.dsl import DSLParseError, parse_rule


def test_parse_and_evaluate_basic():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [0, 0, 1]}, index=pd.date_range("2024-01-01", periods=3, freq="H"))
    features = {"a": df["a"], "b": df["b"].astype(bool)}
    expr = parse_rule("a > 1 AND b")
    result = expr.evaluate(features)
    assert result.sum() == 1


def test_invalid_token():
    try:
        parse_rule("a >> 1")
    except DSLParseError:
        return
    raise AssertionError("Expected DSLParseError")
