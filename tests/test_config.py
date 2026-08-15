from pathlib import Path

import pytest
from pydantic import ValidationError

from ticker.config import IndicatorsConfig, TickerConfig, load_config


def test_default_config():
    config = TickerConfig(symbol="BTC/USD")
    assert config.exchange == "TWELVEDATA"
    assert config.timeframe == "1h"
    assert config.limit == 500
    assert config.output_mode == "latest"

def test_valid_timeframes():
    for tf in ["1min", "5min", "15min", "30min", "45min", "1h", "2h", "4h", "1day", "1week", "1month"]:
        config = TickerConfig(symbol="BTC/USD", timeframe=tf)
        assert config.timeframe == tf

def test_invalid_timeframe():
    with pytest.raises(ValidationError):
        TickerConfig(symbol="BTC/USD", timeframe="2d")

def test_limit_bounds():
    with pytest.raises(ValidationError):
        TickerConfig(symbol="BTC/USD", limit=0)
    with pytest.raises(ValidationError):
        TickerConfig(symbol="BTC/USD", limit=5001)

    config = TickerConfig(symbol="BTC/USD", limit=1)
    assert config.limit == 1
    config2 = TickerConfig(symbol="BTC/USD", limit=5000)
    assert config2.limit == 5000

def test_indicators_config():
    config = IndicatorsConfig(
        rsi={"period": 14},
        ema={"periods": [50, 200]}
    )
    assert config.rsi is not None
    assert config.ema is not None
    assert config.sma is None

def test_load_config_from_file(tmp_path):
    config_file = tmp_path / "ticker.yaml"
    config_file.write_text("""
symbol: ETH/USD
exchange: CUSTOM
timeframe: 4h
limit: 100
indicators:
  rsi:
    period: 14
""")
    config = load_config(config_file)
    assert config.symbol == "ETH/USD"
    assert config.exchange == "CUSTOM"
    assert config.timeframe == "4h"
    assert config.limit == 100
    assert config.indicators is not None
    assert config.indicators.rsi is not None

def test_load_config_missing_file():
    with pytest.raises(FileNotFoundError):
        load_config(Path("nonexistent.yaml"))

def test_load_config_invalid_yaml(tmp_path):
    config_file = tmp_path / "invalid.yaml"
    config_file.write_text("invalid: [yaml: content")
    with pytest.raises(Exception):
        load_config(config_file)
