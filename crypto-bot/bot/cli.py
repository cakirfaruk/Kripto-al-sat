"""CLI for the crypto trading research system."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
import typer

from bot.config import load_config
from bot.data.fetch import fetch_market_data
from bot.optimize.search_buy import optimize_buy
from bot.optimize.search_sell import optimize_sell
from bot.pairing.pairer import candidate_pairs
from bot.pairing.simulator import simulate_pairs
from bot.strategy.rules import load_seeds
from bot.trading import paper_trader, live_trader
from bot.utils.logging import configure_logging

app = typer.Typer(help="Crypto trading research system")


@app.command("data.fetch")
def data_fetch(
    symbol: Optional[str] = typer.Option(None),
    interval: Optional[str] = typer.Option(None),
    days: Optional[int] = typer.Option(None),
    force_refresh: bool = typer.Option(False),
) -> None:
    config = load_config()
    configure_logging(config.log_level, config.runs_dir)
    df = fetch_market_data(config, symbol=symbol, interval=interval, days=days, force_refresh=force_refresh)
    typer.echo(f"Fetched {len(df)} rows for {symbol or config.data.symbol}")


@app.command("optimize.buy")
def optimize_buy_cmd(
    generations: int = typer.Option(2),
    population: int = typer.Option(10),
    random_seed: int = typer.Option(42),
) -> None:
    config = load_config()
    configure_logging(config.log_level, config.runs_dir)
    df = fetch_market_data(config)
    seeds = load_seeds(Path("bot/strategy/seeds"))
    run_dir = optimize_buy(df, seeds, config, generations=generations, population=population, random_seed=random_seed)
    typer.echo(f"BUY optimization completed: {run_dir}")


@app.command("optimize.sell")
def optimize_sell_cmd(
    generations: int = typer.Option(2),
    population: int = typer.Option(10),
    random_seed: int = typer.Option(24),
) -> None:
    config = load_config()
    configure_logging(config.log_level, config.runs_dir)
    df = fetch_market_data(config)
    seeds = load_seeds(Path("bot/strategy/seeds"))
    run_dir = optimize_sell(df, seeds, config, generations=generations, population=population, random_seed=random_seed)
    typer.echo(f"SELL optimization completed: {run_dir}")


@app.command("pair.simulate")
def pair_simulate(
    initial_equity: float = typer.Option(1000.0),
) -> None:
    config = load_config()
    configure_logging(config.log_level, config.runs_dir)
    df = fetch_market_data(config)
    seeds = load_seeds(Path("bot/strategy/seeds"))
    buy_strategies = [s for s in seeds if s.name.startswith("BUY_")]
    sell_strategies = [s for s in seeds if s.name.startswith("SELL_")]
    pairs = candidate_pairs(buy_strategies, sell_strategies, top_k=5)
    results = simulate_pairs(df, pairs, config, initial_equity=initial_equity)
    typer.echo(f"Simulated {len(results)} pairs")


@app.command("trade.paper")
def trade_paper() -> None:
    paper_trader.run()


@app.command("trade.live")
def trade_live(
    live: bool = typer.Option(False, help="Execute live trades"),
    i_know_the_risks: bool = typer.Option(False, help="Acknowledge live trading risks"),
) -> None:
    live_trader.run(live=live, acknowledge_risk=i_know_the_risks)


if __name__ == "__main__":
    app()
