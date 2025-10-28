# Crypto Bot (Educational Research System)

## Overview
This repository implements a research-first, safety-conscious crypto trading platform built in Python 3.11. It focuses on deterministic data pipelines, transparent metrics, and modular strategy experimentation. The system integrates TA-inspired indicators (with pure Python fallbacks) and Binance-compatible market data tooling. BUY and SELL strategy logic is evaluated under custom success definitions and later paired for walk-forward simulations, paper trading, or educational live runs.

> **Warning**: This project is for educational purposes only. Digital assets are volatile and you can lose everything. Never trade live funds without doing your own research and understanding the risks.

## Repository Layout
```
crypto-bot/
  bot/
    config.py                # Runtime configuration loader
    cli.py                   # Typer CLI entry point
    data/                    # Binance + cache adapters
    indicators/              # TA-Lib wrapper + feature factory
    strategy/                # Strategy DSL, interpreter, evaluators
    backtest/                # Engine, metrics, artifacts
    optimize/                # Genetic/Bayesian stubs + self-reflection
    pairing/                 # BUY/SELL pairing simulator
    trading/                 # Paper/live runtime helpers
  artifacts/                 # Frozen best pair placeholder
  runs/                      # Generated automatically per optimization run
  tests/                     # Pytest suite and synthetic datasets
  pyproject.toml             # Project metadata & tooling config
  requirements.txt           # Syncs with pyproject
  .env.example               # Environment variables template
```

## Quick Start
```bash
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m bot data.fetch --symbol BTCUSDT --interval 1h --days 365
python -m bot optimize.buy  --symbol BTCUSDT --interval 1h --generations 8 --population 40
python -m bot optimize.sell --symbol BTCUSDT --interval 1h --generations 8 --population 40
python -m bot pair.simulate --symbol BTCUSDT --interval 1h --initial-equity 1000
python -m bot trade.paper   --symbol BTCUSDT --interval 1h
# (Optional) Live at your own risk:
python -m bot trade.live --symbol BTCUSDT --interval 1h --i-know-the-risks --live
```

## Environment Setup
1. Copy `.env.example` to `.env` and populate keys:
   ```
   BINANCE_API_KEY=
   BINANCE_API_SECRET=
   USE_CONNECTOR=true
   SYMBOL=BTCUSDT
   INTERVAL=1h
   ```
2. **TA-Lib Installation**
   - Linux/macOS: follow [TA-Lib official install guide](https://ta-lib.github.io/ta-lib-python/).
   - Windows: install build tools (see `scripts/setup_windows.ps1`) and download pre-built wheels from the same documentation.
   - If TA-Lib is absent, pure Python fallbacks are used for EMA, RSI, and ATR.
3. Install dependencies via `pip install -r requirements.txt`.

## Data & Exchange Layer
- Uses Binance REST API (Spot) via requests or the official Binance Connector (when installed).
- Historical OHLCV is cached as Parquet in `DATA_DIR`.
- Exchange filters (tick size, step size, min notional) enforced using Decimal arithmetic. Unit tests cover rounding behaviour.
- Rate limits respected with exponential backoff and logging of `X-MBX-USED-WEIGHT-*` headers.

## Strategy DSL & Seeds
- Formal grammar supports `AND/OR/NOT`, numeric comparisons, and boolean features. See `bot/strategy/dsl.py` for the JSON schema.
- Twelve seed strategies (`bot/strategy/seeds/`) bootstrap the optimizer (6 BUY, 6 SELL) covering RSI pullbacks, Donchian breakouts, Bollinger reversions, etc.
- Interpreter guarantees no look-ahead bias by shifting features one bar.

## Custom Success Metrics
- **BUY**: success if the max high within the next `N=20` candles exceeds entry price by >0.02%. Ranking uses signal count + average uplift.
- **SELL**: success if the next candle’s low drops below entry (with epsilon). Ranking uses signal count + success rate.
- Pair simulator enforces SELL within 20 candles of BUY; otherwise the trade exits via timeout and is logged accordingly.

## Optimizer & Self-Reflection
- Genetic mutations tweak thresholds/periods across generations; placeholders exist for Bayesian tuning.
- After each run, a Markdown “lab notebook” summarises diagnostics and suggested tweaks.
- Top strategies are persisted in `runs/<timestamp>/` with metrics, configs, and lab notes.

## Backtesting & Pairing
- Vectorised engine accounts for fees, slippage, and synergy windows.
- Walk-forward helpers split data into rolling train/validate slices.
- Pair simulator ranks BUY/SELL combinations by final equity and exports the winner to `artifacts/best_pair/` (strategy JSON + `signal_fn.py`).

## Trading Modes
- `bot trading.paper` replays the frozen strategy against recent data without placing orders.
- `bot trading.live` is a stub requiring explicit `--i-know-the-risks` and still refuses to trade (safety-first default).
- Position sizing and risk modules enforce exchange filters and circuit breakers.

## Testing & Tooling
- Run `pytest` for the unit test suite (covers DSL parsing, no-lookahead guard, metrics, exchange filters, optimizer smoke tests, CLI).
- Lint/format/type-check with `ruff`, `black`, `mypy` (configured in `pyproject.toml`).

## Risk & Compliance Checklist
- Never hardcode API keys; load them from `.env` via the provided template.
- Validate exchange filters (tick size, step size, min notional) on every order; the helper logs whether orders are accepted or rejected.
- Keep `AUTO_BUMP_TO_MIN_NOTIONAL` disabled unless you fully understand the impact; when enabled, verify balances cover the bumped quantity.
- Monitor `X-MBX-USED-WEIGHT-*` headers and respect Binance rate limits; transient 429/418 responses trigger exponential backoff.
- Default to paper trading; enable live mode only after replaying recent history and reviewing generated trade logs in `runs/<timestamp>/`.
- Trigger the circuit breaker if drawdown breaches your configured threshold before resuming any automation.

## References
- Binance API docs: [developers.binance.com](https://developers.binance.com/docs/binance-spot-api-docs/rest-api)
- TA-Lib Python wrapper: [ta-lib.github.io](https://ta-lib.github.io/ta-lib-python/)
- CCXT (future adapter): [docs.ccxt.com](https://docs.ccxt.com/)
