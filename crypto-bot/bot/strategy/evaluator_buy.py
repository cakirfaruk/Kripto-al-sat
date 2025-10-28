"""BUY strategy evaluator implementing custom success metrics."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd


@dataclass(slots=True)
class BuyEvaluation:
    signal_count: int
    average_uplift: float
    success_rate: float
    details: pd.DataFrame


class BuyEvaluator:
    def __init__(self, forward_window: int = 20, epsilon: float = 0.0002):
        self.forward_window = forward_window
        self.epsilon = epsilon

    def evaluate(self, df: pd.DataFrame, buy_signals: pd.Series) -> BuyEvaluation:
        entries = df[buy_signals]
        records: List[Dict[str, float]] = []
        highs = df["high"]
        for timestamp, row in entries.iterrows():
            window = highs.loc[timestamp :].iloc[1 : self.forward_window + 1]
            if window.empty:
                continue
            max_high = window.max()
            uplift = float(max_high / row["close"])
            success = uplift > 1 + self.epsilon
            records.append(
                {
                    "timestamp": timestamp,
                    "entry_price": float(row["close"]),
                    "max_high": float(max_high),
                    "uplift": uplift,
                    "success": success,
                }
            )
        result_df = pd.DataFrame(records).set_index("timestamp") if records else pd.DataFrame()
        signal_count = len(records)
        average_uplift = float(result_df["uplift"].mean()) if signal_count else 0.0
        success_rate = float(result_df["success"].mean()) if signal_count else 0.0
        return BuyEvaluation(
            signal_count=signal_count,
            average_uplift=average_uplift,
            success_rate=success_rate,
            details=result_df,
        )


__all__ = ["BuyEvaluator", "BuyEvaluation"]
