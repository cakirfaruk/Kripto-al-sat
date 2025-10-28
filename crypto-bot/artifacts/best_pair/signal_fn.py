from __future__ import annotations

import pandas as pd

from bot.strategy.dsl import StrategyDefinition
from bot.strategy.interpreter import StrategyInterpreter


def emit_signals(df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    definition = StrategyDefinition(
        name="frozen_placeholder",
        features=[{"type": "EMA", "name": "ema21", "params": {"period": 21}}],
        buy_rule="ema21 > close",
        sell_rule="ema21 < close",
        filters={},
    )
    interpreter = StrategyInterpreter(definition)
    signals = interpreter.evaluate(df)
    return signals.buy, signals.sell
