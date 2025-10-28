"""Self-reflection heuristics producing a lab notebook."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd

from bot.utils.files import ensure_dir


TEMPLATE = """# Lab Notebook

## Diagnostics

### BUY success regimes
{buy_table}

### SELL success timing
{sell_table}

### Trade Count Bottlenecks
{trade_bottlenecks}

### Validation Stability
{validation_stats}

## Proposed Actions
- Relax strict filters if trade count is low.
- Mutate RSI thresholds by +/-10% when clustered in extremes.
- Introduce TIMEOUT_20 when SELLs exceed synergy window.
- Increase parsimony penalty if validation variance grows.
"""


def build_lab_notebook(
    run_dir: Path,
    buy_details: pd.DataFrame,
    sell_details: pd.DataFrame,
    validation_metrics: Dict[str, float],
) -> Path:
    ensure_dir(run_dir)
    buy_table = buy_details.describe().to_markdown() if not buy_details.empty else "No BUY trades"
    sell_table = sell_details.describe().to_markdown() if not sell_details.empty else "No SELL trades"
    trade_bottlenecks = f"Signals: {len(buy_details)} BUY / {len(sell_details)} SELL"
    validation_stats = "\n".join([f"- {k}: {v:.4f}" for k, v in validation_metrics.items()])
    content = TEMPLATE.format(
        buy_table=buy_table,
        sell_table=sell_table,
        trade_bottlenecks=trade_bottlenecks,
        validation_stats=validation_stats,
    )
    path = run_dir / "lab_notebook.md"
    path.write_text(content)
    return path


__all__ = ["build_lab_notebook"]
