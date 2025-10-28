from __future__ import annotations

import pandas as pd

from bot.strategy.dsl import StrategyDefinition
from bot.strategy.interpreter import StrategyInterpreter


def test_no_lookahead_current_candle_excluded():
    index = pd.date_range("2024-01-01", periods=5, freq="H", tz="UTC")
    df = pd.DataFrame(
        {
            "open": [1, 2, 3, 4, 100],
            "high": [1, 2, 3, 4, 100],
            "low": [1, 2, 3, 4, 100],
            "close": [1, 2, 3, 4, 100],
            "volume": [100, 100, 100, 100, 100],
        },
        index=index,
    )
    definition = StrategyDefinition(
        name="lookahead_test",
        features=[{"type": "EMA", "name": "ema3", "params": {"period": 3}}],
        buy_rule="ema3 > 50",
        sell_rule="ema3 > 50",
        filters={},
    )
    interpreter = StrategyInterpreter(definition)
    signals = interpreter.evaluate(df)
    assert not signals.buy.iloc[-1]
