from __future__ import annotations

import pandas as pd

from bot.strategy.dsl import StrategyDefinition
from bot.strategy.interpreter import StrategyInterpreter


def test_interpreter_no_lookahead(sanity_df: pd.DataFrame) -> None:
    definition = StrategyDefinition(
        name="test",
        features=[
            {"type": "EMA", "name": "ema21", "params": {"period": 3}},
            {"type": "RSI", "name": "rsi14", "params": {"period": 3}},
        ],
        buy_rule="ema21 > close",
        sell_rule="rsi14 > 70",
        filters={},
    )
    interpreter = StrategyInterpreter(definition)
    signals = interpreter.evaluate(sanity_df)
    assert not signals.buy.iloc[0]
    assert not signals.sell.iloc[0]
    assert signals.features.isnull().iloc[0].all()
