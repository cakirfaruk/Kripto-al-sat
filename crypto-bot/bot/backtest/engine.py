"""Vectorised backtest engine enforcing synergy constraints."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import List, Optional

import pandas as pd


@dataclass(slots=True)
class Trade:
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    entry_price: float
    exit_price: float
    exit_reason: str
    pnl: float


@dataclass(slots=True)
class BacktestResult:
    trades: pd.DataFrame
    equity_curve: pd.Series
    statistics: dict


class BacktestEngine:
    def __init__(
        self,
        fees_bps: float = 10.0,
        slippage_bps: float = 2.0,
        synergy_window: int = 20,
        initial_equity: float = 1000.0,
    ) -> None:
        self.fees_bps = fees_bps
        self.slippage_bps = slippage_bps
        self.synergy_window = synergy_window
        self.initial_equity = initial_equity

    def _apply_costs(self, price: float) -> float:
        cost_multiplier = 1 + (self.fees_bps + self.slippage_bps) / 10000
        return price * cost_multiplier

    def _apply_exit_costs(self, price: float) -> float:
        cost_multiplier = 1 - (self.fees_bps + self.slippage_bps) / 10000
        return price * cost_multiplier

    def run(self, df: pd.DataFrame, buy: pd.Series, sell: pd.Series) -> BacktestResult:
        trades: List[Trade] = []
        equity = self.initial_equity
        equity_curve = []
        equity_index: List[pd.Timestamp] = []

        open_trade: Optional[Trade] = None
        buy_index = buy[buy].index
        sell_index = sell[sell].index

        sell_iter = iter(sell_index)
        next_sell = next(sell_iter, None)
        last_entry_time: Optional[pd.Timestamp] = None
        last_entry_price: Optional[float] = None

        for timestamp, row in df.iterrows():
            price = float(row["close"])
            equity_index.append(timestamp)
            equity_curve.append(equity)

            if open_trade is None and timestamp in buy_index:
                entry_price = self._apply_costs(price)
                open_trade = Trade(
                    entry_time=timestamp,
                    exit_time=timestamp,
                    entry_price=entry_price,
                    exit_price=entry_price,
                    exit_reason="open",
                    pnl=0.0,
                )
                last_entry_time = timestamp
                last_entry_price = entry_price
                continue

            if open_trade is not None:
                bar_diff = df.index.get_loc(timestamp) - df.index.get_loc(open_trade.entry_time)
                if next_sell is not None and timestamp == next_sell:
                    next_sell = next(sell_iter, None)
                    if bar_diff <= self.synergy_window:
                        exit_price = self._apply_exit_costs(price)
                        pnl = exit_price - open_trade.entry_price
                        trade = Trade(
                            entry_time=open_trade.entry_time,
                            exit_time=timestamp,
                            entry_price=open_trade.entry_price,
                            exit_price=exit_price,
                            exit_reason="signal",
                            pnl=pnl,
                        )
                        trades.append(trade)
                        equity += pnl
                        open_trade = None
                        continue
                if bar_diff >= self.synergy_window:
                    exit_price = self._apply_exit_costs(price)
                    pnl = exit_price - open_trade.entry_price
                    trade = Trade(
                        entry_time=open_trade.entry_time,
                        exit_time=timestamp,
                        entry_price=open_trade.entry_price,
                        exit_price=exit_price,
                        exit_reason="timeout",
                        pnl=pnl,
                    )
                    trades.append(trade)
                    equity += pnl
                    open_trade = None
                    last_entry_time = None
                    last_entry_price = None
                    continue

            if open_trade is None and last_entry_time is not None and timestamp in sell_index:
                bar_diff = df.index.get_loc(timestamp) - df.index.get_loc(last_entry_time)
                if bar_diff > self.synergy_window and last_entry_price is not None:
                    exit_price = self._apply_exit_costs(price)
                    pnl = exit_price - last_entry_price
                    trade = Trade(
                        entry_time=last_entry_time,
                        exit_time=timestamp,
                        entry_price=last_entry_price,
                        exit_price=exit_price,
                        exit_reason="timeout",
                        pnl=pnl,
                    )
                    trades.append(trade)
                    equity += pnl
                    last_entry_time = None
                    last_entry_price = None

        trades_df = pd.DataFrame([asdict(trade) for trade in trades]) if trades else pd.DataFrame()
        equity_series = pd.Series(equity_curve, index=equity_index)
        statistics = {
            "final_equity": float(equity_series.iloc[-1]) if not equity_series.empty else self.initial_equity,
            "trade_count": len(trades_df),
            "avg_pnl": float(trades_df["pnl"].mean()) if not trades_df.empty else 0.0,
        }
        return BacktestResult(trades=trades_df, equity_curve=equity_series, statistics=statistics)


__all__ = ["BacktestEngine", "BacktestResult", "Trade"]
