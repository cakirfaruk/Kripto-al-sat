from __future__ import annotations

import pandas as pd

from bot.strategy.evaluator_buy import BuyEvaluator
from bot.strategy.evaluator_sell import SellEvaluator


def test_buy_success_metric(sanity_df):
    evaluator = BuyEvaluator(forward_window=20)
    buy_signals = pd.Series(False, index=sanity_df.index)
    buy_signals.iloc[7] = True
    buy_signals.iloc[18] = True
    result = evaluator.evaluate(sanity_df, buy_signals)
    assert result.signal_count == 2
    assert result.success_rate >= 0.5


def test_sell_success_metric(sanity_df):
    evaluator = SellEvaluator()
    sell_signals = pd.Series(False, index=sanity_df.index)
    sell_signals.iloc[21] = True
    result = evaluator.evaluate(sanity_df, sell_signals)
    assert result.signal_count == 1
    assert result.success_rate in {0.0, 1.0}
