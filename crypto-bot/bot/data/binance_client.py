"""Binance data access layer with connector and REST fallbacks."""
from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional

import requests

from bot.utils.logging import get_logger
from bot.utils.time import UTC, ensure_utc, to_timestamp_ms

try:  # pragma: no cover - optional dependency
    from binance.spot import Spot as BinanceConnector
except Exception:  # pragma: no cover
    BinanceConnector = None

try:  # pragma: no cover - optional dependency
    from binance.client import Client as PythonBinanceClient
except Exception:  # pragma: no cover
    PythonBinanceClient = None


logger = get_logger(__name__)


@dataclass(slots=True)
class BinanceCredentials:
    api_key: Optional[str] = None
    api_secret: Optional[str] = None

    @classmethod
    def from_env(cls) -> "BinanceCredentials":
        return cls(api_key=os.getenv("BINANCE_API_KEY"), api_secret=os.getenv("BINANCE_API_SECRET"))


class RateLimitError(Exception):
    """Raised when the API rate limit is hit repeatedly."""


class BinanceClient:
    """Client wrapper supporting both connector and python-binance libraries."""

    base_url = "https://api.binance.com"

    def __init__(self, use_connector: bool = True, credentials: Optional[BinanceCredentials] = None) -> None:
        self.credentials = credentials or BinanceCredentials.from_env()
        self.use_connector = use_connector and BinanceConnector is not None
        if self.use_connector:
            self._client = BinanceConnector(api_key=self.credentials.api_key, api_secret=self.credentials.api_secret)
        elif PythonBinanceClient is not None:
            self._client = PythonBinanceClient(api_key=self.credentials.api_key, api_secret=self.credentials.api_secret)
        else:
            self._client = None

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Perform a REST GET with retry/backoff."""
        params = params or {}
        url = f"{self.base_url}{path}"
        backoff = 1.0
        for attempt in range(6):
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                self._log_rate_limit(response.headers)
                return response.json()
            if response.status_code in {418, 429}:
                jitter = 0.1 * (attempt + 1)
                time.sleep(backoff + jitter)
                backoff *= 2
                continue
            response.raise_for_status()
        raise RateLimitError("Exceeded retries for Binance API")

    @staticmethod
    def _log_rate_limit(headers: Dict[str, Any]) -> None:
        used = headers.get("X-MBX-USED-WEIGHT-1M")
        remaining = headers.get("X-MBX-USED-WEIGHT-1M-REM")
        if used:
            logger.debug("binance.rate_limit", used=used, remaining=remaining)

    def get_exchange_info(self, symbol: str) -> Dict[str, Any]:
        if self._client and hasattr(self._client, "exchange_info"):
            data = self._client.exchange_info(symbol=symbol)
        else:
            data = self._get("/api/v3/exchangeInfo", params={"symbol": symbol})
        return data

    def _connector_klines(self, symbol: str, interval: str, start_ms: int, end_ms: Optional[int]) -> List[List[Any]]:
        params = {"symbol": symbol, "interval": interval, "startTime": start_ms, "limit": 1000}
        if end_ms:
            params["endTime"] = end_ms
        if self._client and hasattr(self._client, "klines"):
            return self._client.klines(**params)
        raise RuntimeError("Connector client not available")

    def _rest_klines(self, symbol: str, interval: str, start_ms: int, end_ms: Optional[int]) -> List[List[Any]]:
        params = {"symbol": symbol, "interval": interval, "startTime": start_ms, "limit": 1000}
        if end_ms:
            params["endTime"] = end_ms
        return self._get("/api/v3/klines", params=params)

    def get_klines(
        self,
        symbol: str,
        interval: str,
        start: datetime,
        end: Optional[datetime] = None,
    ) -> Iterable[List[Any]]:
        """Iterate over klines with pagination respecting limits."""
        start_ms = to_timestamp_ms(ensure_utc(start))
        end_ms = to_timestamp_ms(ensure_utc(end)) if end else None

        fetcher = self._connector_klines if self.use_connector else self._rest_klines

        current_start = start_ms
        while True:
            batch = fetcher(symbol, interval, current_start, end_ms)
            if not batch:
                break
            for candle in batch:
                yield candle
            last_open_time = batch[-1][0]
            next_start = last_open_time + 1
            if end_ms and next_start >= end_ms:
                break
            current_start = next_start

    def klines_to_dataframe(self, klines: Iterable[List[Any]]) -> "pd.DataFrame":  # type: ignore[name-defined]
        import pandas as pd

        records = list(klines)
        if not records:
            return pd.DataFrame(columns=["open_time", "open", "high", "low", "close", "volume"])
        df = pd.DataFrame(
            records,
            columns=[
                "open_time",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "close_time",
                "quote_asset_volume",
                "number_of_trades",
                "taker_buy_base_volume",
                "taker_buy_quote_volume",
                "ignore",
            ],
        )
        df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
        numeric_cols = ["open", "high", "low", "close", "volume"]
        df[numeric_cols] = df[numeric_cols].astype(float)
        return df[["open_time", "open", "high", "low", "close", "volume"]]

    def fetch_historical(
        self,
        symbol: str,
        interval: str,
        days: int,
        end: Optional[datetime] = None,
    ) -> "pd.DataFrame":  # type: ignore[name-defined]
        import pandas as pd

        end_dt = ensure_utc(end or datetime.now(tz=UTC))
        start_dt = end_dt - timedelta(days=days)
        klines = list(self.get_klines(symbol=symbol, interval=interval, start=start_dt, end=end_dt))
        df = self.klines_to_dataframe(klines)
        df = df.set_index("open_time").sort_index()
        df = df[~df.index.duplicated(keep="first")]
        return df


__all__ = ["BinanceClient", "BinanceCredentials", "RateLimitError"]
