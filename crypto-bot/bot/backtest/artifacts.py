"""Artifact helpers for saving experiment results."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from bot.utils.files import ensure_dir


def save_artifact(data: Any, path: Path) -> Path:
    ensure_dir(path.parent)
    if isinstance(data, (dict, list)):
        path.write_text(json.dumps(data, indent=2))
    elif isinstance(data, pd.DataFrame):
        data.to_csv(path)
    elif isinstance(data, pd.Series):
        data.to_csv(path)
    else:
        path.write_text(str(data))
    return path


def save_run_bundle(run_dir: Path, bundle: Dict[str, Any]) -> None:
    for name, content in bundle.items():
        save_artifact(content, run_dir / name)


__all__ = ["save_artifact", "save_run_bundle"]
