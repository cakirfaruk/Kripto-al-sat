"""SELL strategy evaluator implementing custom success metrics."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd


@dataclass(slots=True)
class SellEvaluation:
    signal_count: int
    success_rate: float
    average_improvement: float
    details: pd.DataFrame


class SellEvaluator:
    def __init__(self, forward_window: int = 1, epsilon: float = 0.0002):
        self.forward_window = forward_window
        self.epsilon = epsilon

    def evaluate(self, df: pd.DataFrame, sell_signals: pd.Series) -> SellEvaluation:
        entries = df[sell_signals]
        records: List[Dict[str, float]] = []
        lows = df["low"]
        for timestamp, row in entries.iterrows():
            window = lows.loc[timestamp :].iloc[1 : self.forward_window + 1]
            if window.empty:
                continue
            min_low = window.min()
            improvement = float(row["close"] / min_low) if min_low else 0.0
            success = (min_low / row["close"]) < 1 - self.epsilon
            records.append(
                {
                    "timestamp": timestamp,
                    "entry_price": float(row["close"]),
                    "min_low_next": float(min_low),
                    "improvement": improvement,
                    "success": success,
                }
            )
        result_df = pd.DataFrame(records).set_index("timestamp") if records else pd.DataFrame()
        signal_count = len(records)
        success_rate = float(result_df["success"].mean()) if signal_count else 0.0
        average_improvement = float(result_df["improvement"].mean()) if signal_count else 0.0
        return SellEvaluation(
            signal_count=signal_count,
            success_rate=success_rate,
            average_improvement=average_improvement,
            details=result_df,
        )


__all__ = ["SellEvaluator", "SellEvaluation"]
