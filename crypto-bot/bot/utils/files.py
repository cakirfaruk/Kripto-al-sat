"""File-system helpers."""
from __future__ import annotations

from pathlib import Path
from typing import Iterable


def ensure_dir(path: Path) -> Path:
    """Ensure the directory exists."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_text(path: Path, content: str) -> None:
    """Write text to path, ensuring parent directories."""
    ensure_dir(path.parent)
    path.write_text(content)


def list_files(path: Path, pattern: str = "*.json") -> Iterable[Path]:
    """List files matching pattern within path."""
    if not path.exists():
        return []
    return sorted(path.glob(pattern))


__all__ = ["ensure_dir", "write_text", "list_files"]
