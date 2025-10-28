"""Strategy interpreter turning DSL definitions into signals."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Set

import pandas as pd

from bot.indicators.features import compute_features
from bot.strategy.dsl import StrategyDefinition, StrategyRuleNode, parse_rule


@dataclass(slots=True)
class StrategySignals:
    features: pd.DataFrame
    buy: pd.Series
    sell: pd.Series


class StrategyInterpreter:
    """Interpret a strategy definition into executable buy/sell signals."""

    def __init__(self, definition: StrategyDefinition):
        self.definition = definition
        self.buy_ast = parse_rule(definition.buy_rule)
        self.sell_ast = parse_rule(definition.sell_rule)
        self.identifier_set: Set[str] = set()
        self._collect_identifiers(self.buy_ast, self.identifier_set)
        self._collect_identifiers(self.sell_ast, self.identifier_set)
        for value in definition.filters.values():
            if isinstance(value, str):
                filter_ast = parse_rule(value)
                self._collect_identifiers(filter_ast, self.identifier_set)

    def _collect_identifiers(self, node: StrategyRuleNode, acc: Set[str]) -> None:
        if node.op == "LITERAL" and node.value:
            acc.add(node.value)
        if node.left:
            self._collect_identifiers(node.left, acc)
        if node.right:
            self._collect_identifiers(node.right, acc)

    def _synthetic_features(self, df: pd.DataFrame) -> pd.DataFrame:
        columns: Dict[str, pd.Series] = {}
        index = df.index
        for name in self.identifier_set:
            if name.startswith("TIMEOUT_"):
                columns[name] = pd.Series(False, index=index, dtype=object).shift(1)
            elif name.startswith("TRAIL_ATR"):
                columns[name] = pd.Series(False, index=index, dtype=object).shift(1)
        if not columns:
            return pd.DataFrame(index=index)
        return pd.DataFrame(columns)

    def _base_features(self, df: pd.DataFrame) -> pd.DataFrame:
        base = df[["open", "high", "low", "close", "volume"]].copy()
        return base.shift(1)

    def _build_feature_map(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        feature_df = compute_features(df, self.definition.features)
        synthetic = self._synthetic_features(df)
        base = self._base_features(df)
        combined = pd.concat([feature_df, synthetic, base], axis=1)
        return {col: combined[col] for col in combined.columns}

    def _apply_filters(self, df: pd.DataFrame, feature_map: Dict[str, pd.Series]) -> pd.Series:
        mask = pd.Series(True, index=df.index)
        for key, value in self.definition.filters.items():
            if key == "min_volume_quote":
                vol = (df["close"] * df["volume"]).shift(1)
                mask &= vol >= float(value)
            elif isinstance(value, str):
                ast = parse_rule(value)
                mask &= ast.evaluate(feature_map)
        return mask.fillna(False)

    def evaluate(self, df: pd.DataFrame) -> StrategySignals:
        feature_map = self._build_feature_map(df)
        buy = self.buy_ast.evaluate(feature_map)
        sell = self.sell_ast.evaluate(feature_map)
        filter_mask = self._apply_filters(df, feature_map)
        buy &= filter_mask
        sell &= filter_mask
        features = pd.DataFrame(feature_map)
        return StrategySignals(features=features, buy=buy.fillna(False), sell=sell.fillna(False))


__all__ = ["StrategyInterpreter", "StrategySignals"]
