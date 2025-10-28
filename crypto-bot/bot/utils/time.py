"""Time utilities for consistent timezone handling."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

import pandas as pd


UTC = timezone.utc


def ensure_utc(dt: datetime) -> datetime:
    """Ensure a datetime is timezone-aware in UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(tz=UTC)


def to_timestamp_ms(dt: datetime) -> int:
    """Convert datetime to milliseconds."""
    return int(ensure_utc(dt).timestamp() * 1000)


def to_datetime_index(timestamps: Iterable[int]) -> pd.DatetimeIndex:
    """Convert millisecond timestamps to UTC DatetimeIndex."""
    return pd.to_datetime(list(timestamps), unit="ms", utc=True)


__all__ = ["UTC", "ensure_utc", "utc_now", "to_timestamp_ms", "to_datetime_index"]
