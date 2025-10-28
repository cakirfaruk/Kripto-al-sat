from __future__ import annotations

import pandas as pd

from bot.backtest.engine import BacktestEngine


def test_backtest_synergy_and_timeout():
    index = pd.date_range("2024-01-01", periods=10, freq="H", tz="UTC")
    df = pd.DataFrame({"close": [100 + i for i in range(10)]}, index=index)
    buy = pd.Series(False, index=index)
    sell = pd.Series(False, index=index)
    buy.iloc[1] = True
    sell.iloc[5] = True
    sell.iloc[9] = True
    engine = BacktestEngine(synergy_window=4, fees_bps=0, slippage_bps=0)
    result = engine.run(df, buy, sell)
    assert len(result.trades) == 2
    assert result.trades.iloc[0]["exit_reason"] == "signal"
    assert result.trades.iloc[1]["exit_reason"] == "timeout"
