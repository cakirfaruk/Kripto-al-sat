from __future__ import annotations

from pathlib import Path

from bot.config import RuntimeConfig
from bot.optimize.search_buy import optimize_buy
from bot.optimize.search_sell import optimize_sell
from bot.strategy.rules import load_seeds


def test_optimize_buy_sell(tmp_path, sanity_df):
    config = RuntimeConfig()
    config.runs_dir = tmp_path / "runs"
    config.artifacts_dir = tmp_path / "artifacts"
    config.data.data_dir = tmp_path / "data"
    seeds = load_seeds(Path("bot/strategy/seeds"))
    run_dir_buy = optimize_buy(sanity_df, seeds, config, generations=1, population=4, random_seed=1)
    run_dir_sell = optimize_sell(sanity_df, seeds, config, generations=1, population=4, random_seed=2)
    assert run_dir_buy.exists()
    assert run_dir_sell.exists()
    assert (run_dir_buy / "metrics.json").exists()
    assert (run_dir_sell / "metrics.json").exists()
