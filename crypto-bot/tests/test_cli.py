from __future__ import annotations

import pandas as pd
from typer.testing import CliRunner

from bot.cli import app


def test_cli_commands(monkeypatch):
    runner = CliRunner()

    def fake_fetch(*args, **kwargs):
        index = pd.date_range("2024-01-01", periods=3, freq="H", tz="UTC")
        return pd.DataFrame({"open": [1, 2, 3], "high": [1, 2, 3], "low": [1, 2, 3], "close": [1, 2, 3], "volume": [1, 1, 1]}, index=index)

    monkeypatch.setattr("bot.cli.fetch_market_data", fake_fetch)
    monkeypatch.setattr("bot.cli.load_config", lambda: __import__("bot.config", fromlist=["RuntimeConfig"]).RuntimeConfig())
    result = runner.invoke(app, ["data.fetch", "--days", "1"])
    assert result.exit_code == 0
