"""Structured logging helpers."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

import structlog


def _resolve_level(level: str) -> int:
    return getattr(logging, level.upper(), logging.INFO)


def configure_logging(level: str = "INFO", run_dir: Optional[Path] = None) -> None:
    """Configure structlog and stdlib logging."""
    numeric_level = _resolve_level(level)
    logging.basicConfig(level=numeric_level, format="%(message)s")
    processors = [
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer(),
    ]
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(numeric_level),
        logger_factory=structlog.stdlib.LoggerFactory(),
    )
    if run_dir:
        run_dir.mkdir(parents=True, exist_ok=True)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a configured bound logger."""
    return structlog.get_logger(name)


def log_artifact(path: Path, metadata: Optional[Dict[str, Any]] = None) -> None:
    """Emit a structured log about an artifact."""
    logger = get_logger(__name__)
    logger.info("artifact.saved", path=str(path), **(metadata or {}))


__all__ = ["configure_logging", "get_logger", "log_artifact"]
