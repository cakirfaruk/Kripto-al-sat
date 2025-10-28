"""Strategy DSL parsing and schema definitions."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

import pandas as pd

TOKEN_REGEX = re.compile(
    r"\s*(?:(AND|OR|NOT)|([A-Za-z_][A-Za-z0-9_\.]*)|(<=|>=|==|!=|<|>)|(-?[0-9]+\.?[0-9]*)|(\()|(\)))"
)


class DSLParseError(Exception):
    """Raised when the DSL string cannot be parsed."""


@dataclass(slots=True)
class StrategyRuleNode:
    op: str
    left: Optional["StrategyRuleNode"] = None
    right: Optional["StrategyRuleNode"] = None
    value: Optional[str] = None

    def evaluate(self, features: Dict[str, pd.Series]) -> pd.Series:
        if self.op == "LITERAL":
            series = features.get(self.value or "")
            if series is None:
                raise KeyError(f"Feature '{self.value}' not computed")
            if series.dtype == bool:
                return series.fillna(False)
            return series.fillna(0).astype(float) > 0
        if self.op == "VALUE":
            raise DSLParseError("Cannot evaluate standalone value")
        if self.op in {"<", "<=", ">", ">=", "==", "!="}:
            assert self.left and self.right
            left_series = self.left.evaluate_numeric(features)
            right_series = self.right.evaluate_numeric(features)
            return _compare(left_series, right_series, self.op)
        if self.op == "NOT":
            assert self.left
            return ~self.left.evaluate(features)
        if self.op in {"AND", "OR"}:
            assert self.left and self.right
            left_series = self.left.evaluate(features)
            right_series = self.right.evaluate(features)
            return left_series & right_series if self.op == "AND" else left_series | right_series
        if self.op == "PAREN":
            assert self.left
            return self.left.evaluate(features)
        raise DSLParseError(f"Unknown operation {self.op}")

    def evaluate_numeric(self, features: Dict[str, pd.Series]) -> pd.Series:
        if self.op == "LITERAL":
            series = features.get(self.value or "")
            if series is None:
                raise KeyError(f"Feature '{self.value}' not computed")
            return series.astype(float)
        if self.op == "VALUE":
            value = float(self.value) if self.value is not None else 0.0
            reference = next(iter(features.values()))
            return pd.Series(value, index=reference.index)
        raise DSLParseError("Numeric evaluation only supported on literals and values")


def _compare(left: pd.Series, right: pd.Series, op: str) -> pd.Series:
    if op == "<":
        return (left < right).fillna(False)
    if op == "<=":
        return (left <= right).fillna(False)
    if op == ">":
        return (left > right).fillna(False)
    if op == ">=":
        return (left >= right).fillna(False)
    if op == "==":
        return (left == right).fillna(False)
    if op == "!=":
        return (left != right).fillna(False)
    raise DSLParseError(f"Unsupported comparison operator {op}")


@dataclass(slots=True)
class StrategyDefinition:
    name: str
    features: List[Dict[str, object]]
    buy_rule: str
    sell_rule: str
    filters: Dict[str, object] = field(default_factory=dict)


def tokenize(expr: str) -> List[Tuple[str, Optional[str]]]:
    tokens: List[Tuple[str, Optional[str]]] = []
    pos = 0
    while pos < len(expr):
        match = TOKEN_REGEX.match(expr, pos)
        if not match:
            raise DSLParseError(f"Unexpected token at position {pos} in '{expr}'")
        groups = match.groups()
        token_type = None
        value: Optional[str] = None
        if groups[0]:
            token_type = groups[0]
            value = groups[0]
        elif groups[1]:
            token_type = "IDENT"
            value = groups[1]
        elif groups[2]:
            token_type = "OP"
            value = groups[2]
        elif groups[3]:
            token_type = "VALUE"
            value = groups[3]
        elif groups[4]:
            token_type = "LPAREN"
            value = groups[4]
        elif groups[5]:
            token_type = "RPAREN"
            value = groups[5]
        pos = match.end()
        if token_type:
            tokens.append((token_type, value))
    return tokens


class _Parser:
    def __init__(self, tokens: List[Tuple[str, Optional[str]]]):
        self.tokens = tokens
        self.index = 0

    def _peek(self) -> Optional[Tuple[str, Optional[str]]]:
        if self.index >= len(self.tokens):
            return None
        return self.tokens[self.index]

    def _consume(self) -> Tuple[str, Optional[str]]:
        tok = self._peek()
        if tok is None:
            raise DSLParseError("Unexpected end of tokens")
        self.index += 1
        return tok

    def parse_expression(self) -> StrategyRuleNode:
        node = self.parse_term()
        while True:
            tok = self._peek()
            if tok and tok[0] == "OR":
                self._consume()
                node = StrategyRuleNode(op="OR", left=node, right=self.parse_term())
            else:
                break
        return node

    def parse_term(self) -> StrategyRuleNode:
        node = self.parse_factor()
        while True:
            tok = self._peek()
            if tok and tok[0] == "AND":
                self._consume()
                node = StrategyRuleNode(op="AND", left=node, right=self.parse_factor())
            else:
                break
        return node

    def parse_factor(self) -> StrategyRuleNode:
        tok = self._peek()
        if tok is None:
            raise DSLParseError("Unexpected end in factor")
        if tok[0] == "NOT":
            self._consume()
            return StrategyRuleNode(op="NOT", left=self.parse_factor())
        if tok[0] == "LPAREN":
            self._consume()
            expr = self.parse_expression()
            closing = self._consume()
            if closing[0] != "RPAREN":
                raise DSLParseError("Unmatched parenthesis")
            return StrategyRuleNode(op="PAREN", left=expr)
        if tok[0] == "IDENT":
            ident = self._consume()[1]
            next_tok = self._peek()
            if next_tok and next_tok[0] == "OP":
                op = self._consume()[1]
                value_tok = self._consume()
                if value_tok[0] not in {"VALUE", "IDENT"}:
                    raise DSLParseError("Expected literal or identifier after comparison")
                right_node = (
                    StrategyRuleNode(op="LITERAL", value=value_tok[1])
                    if value_tok[0] == "IDENT"
                    else StrategyRuleNode(op="VALUE", value=value_tok[1])
                )
                return StrategyRuleNode(
                    op=op or "",
                    left=StrategyRuleNode(op="LITERAL", value=ident),
                    right=right_node,
                )
            return StrategyRuleNode(op="LITERAL", value=ident)
        if tok[0] == "VALUE":
            value = self._consume()[1]
            return StrategyRuleNode(op="VALUE", value=value)
        raise DSLParseError(f"Unexpected token {tok}")


def parse_rule(rule: str) -> StrategyRuleNode:
    tokens = tokenize(rule)
    parser = _Parser(tokens)
    node = parser.parse_expression()
    if parser._peek() is not None:
        raise DSLParseError("Unexpected trailing tokens")
    return node


STRATEGY_JSON_SCHEMA = {
    "type": "object",
    "required": ["name", "features", "buy_rule", "sell_rule"],
    "properties": {
        "name": {"type": "string"},
        "features": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["type", "name", "params"],
                "properties": {
                    "type": {"type": "string"},
                    "name": {"type": "string"},
                    "params": {"type": "object"},
                },
            },
        },
        "buy_rule": {"type": "string"},
        "sell_rule": {"type": "string"},
        "filters": {"type": "object"},
    },
}


__all__ = [
    "StrategyDefinition",
    "StrategyRuleNode",
    "parse_rule",
    "STRATEGY_JSON_SCHEMA",
    "DSLParseError",
]
