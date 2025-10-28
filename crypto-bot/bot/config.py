"""Configuration management for the trading system."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv
import os


@dataclass(slots=True)
class DataConfig:
    symbol: str = "BTCUSDT"
    interval: str = "1h"
    days: int = 365
    data_dir: Path = Path("./data_cache")


@dataclass(slots=True)
class TradingConfig:
    fees_bps: float = 10.0
    slippage_bps: float = 2.0
    max_position_pct: float = 20.0
    max_concurrent_positions: int = 1
    circuit_breaker_dd_pct: float = 20.0
    auto_bump_to_min_notional: bool = False


@dataclass(slots=True)
class RuntimeConfig:
    use_connector: bool = True
    log_level: str = "INFO"
    runs_dir: Path = Path("./runs")
    artifacts_dir: Path = Path("./artifacts")
    data: DataConfig = field(default_factory=DataConfig)
    trading: TradingConfig = field(default_factory=TradingConfig)


def load_config(path: Optional[Path] = None) -> RuntimeConfig:
    """Load configuration from a YAML file or environment variables."""
    load_dotenv()
    cfg_data: Dict[str, Any] = {}
    if path and path.exists():
        cfg_data = yaml.safe_load(path.read_text()) or {}

    symbol = os.getenv("SYMBOL", cfg_data.get("symbol", DataConfig.symbol))
    interval = os.getenv("INTERVAL", cfg_data.get("interval", DataConfig.interval))
    days = int(os.getenv("DAYS", cfg_data.get("days", DataConfig.days)))
    data_dir = Path(os.getenv("DATA_DIR", cfg_data.get("data_dir", str(DataConfig.data_dir))))

    data_cfg = DataConfig(symbol=symbol, interval=interval, days=days, data_dir=data_dir)

    fees_bps = float(os.getenv("FEES_BPS", cfg_data.get("fees_bps", TradingConfig.fees_bps)))
    slippage_bps = float(
        os.getenv("SLIPPAGE_BPS", cfg_data.get("slippage_bps", TradingConfig.slippage_bps))
    )
    max_position_pct = float(
        os.getenv(
            "MAX_POSITION_PCT",
            cfg_data.get("max_position_pct", TradingConfig.max_position_pct),
        )
    )
    max_concurrent_positions = int(
        os.getenv(
            "MAX_CONCURRENT_POSITIONS",
            cfg_data.get("max_concurrent_positions", TradingConfig.max_concurrent_positions),
        )
    )
    circuit_breaker_dd_pct = float(
        os.getenv(
            "CIRCUIT_BREAKER_DD_PCT",
            cfg_data.get("circuit_breaker_dd_pct", TradingConfig.circuit_breaker_dd_pct),
        )
    )
    auto_bump = str(
        os.getenv(
            "AUTO_BUMP_TO_MIN_NOTIONAL",
            cfg_data.get("auto_bump_to_min_notional", TradingConfig.auto_bump_to_min_notional),
        )
    ).lower() in {"true", "1", "yes"}

    trading_cfg = TradingConfig(
        fees_bps=fees_bps,
        slippage_bps=slippage_bps,
        max_position_pct=max_position_pct,
        max_concurrent_positions=max_concurrent_positions,
        circuit_breaker_dd_pct=circuit_breaker_dd_pct,
        auto_bump_to_min_notional=auto_bump,
    )

    use_connector = str(
        os.getenv("USE_CONNECTOR", cfg_data.get("use_connector", RuntimeConfig.use_connector))
    ).lower() in {"true", "1", "yes"}
    log_level = os.getenv("LOG_LEVEL", cfg_data.get("log_level", RuntimeConfig.log_level))
    runs_dir = Path(os.getenv("RUNS_DIR", cfg_data.get("runs_dir", str(RuntimeConfig.runs_dir))))
    artifacts_dir = Path(
        os.getenv("ARTIFACTS_DIR", cfg_data.get("artifacts_dir", str(RuntimeConfig.artifacts_dir)))
    )

    return RuntimeConfig(
        use_connector=use_connector,
        log_level=log_level,
        runs_dir=runs_dir,
        artifacts_dir=artifacts_dir,
        data=data_cfg,
        trading=trading_cfg,
    )


__all__ = ["RuntimeConfig", "DataConfig", "TradingConfig", "load_config"]
