from __future__ import annotations

import pandas as pd

from bot.backtest.metrics import equity_metrics


def test_equity_metrics_basic():
    equity = pd.Series([1000, 1010, 1020, 1015], index=pd.date_range("2024-01-01", periods=4, freq="H"))
    metrics = equity_metrics(equity)
    assert metrics.final_equity == 1015
    assert metrics.max_drawdown <= 0
