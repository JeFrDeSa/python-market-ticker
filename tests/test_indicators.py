"""Tests for indicator calculations."""

import numpy as np
import pandas as pd
import pytest

from ticker.indicators.base import INDICATOR_REGISTRY
from ticker.indicators.engine import compute_indicators


@pytest.fixture
def sample_ohlcv():
    """Generate synthetic OHLCV data for testing."""
    np.random.seed(42)
    n = 300
    dates = pd.date_range(
        "2024-01-01", periods=n, freq="h"
    )
    close = 100 + np.cumsum(np.random.randn(n) * 0.5)
    df = pd.DataFrame(
        {
            "open": close + np.random.randn(n) * 0.1,
            "high": close
            + abs(np.random.randn(n) * 0.3),
            "low": close
            - abs(np.random.randn(n) * 0.3),
            "close": close,
            "volume": np.random.randint(
                100, 10000, n
            ).astype(float),
        },
        index=dates,
    )
    df.index.name = "timestamp"
    return df


def test_rsi_computation(sample_ohlcv):
    """RSI should return a value between 0 and 100."""
    result = compute_indicators(
        sample_ohlcv, {"rsi": {"period": 14}}
    )
    assert "rsi_14" in result
    val = result["rsi_14"]
    assert val is not None
    assert 0 <= val <= 100


def test_sma_computation(sample_ohlcv):
    """SMA should return float values for each period."""
    result = compute_indicators(
        sample_ohlcv, {"sma": {"periods": [20, 50]}}
    )
    assert "sma_20" in result
    assert "sma_50" in result
    assert isinstance(result["sma_20"], float)
    assert isinstance(result["sma_50"], float)


def test_ema_computation(sample_ohlcv):
    """EMA should return float values for each period."""
    result = compute_indicators(
        sample_ohlcv, {"ema": {"periods": [12, 26]}}
    )
    assert "ema_12" in result
    assert "ema_26" in result
    assert isinstance(result["ema_12"], float)
    assert isinstance(result["ema_26"], float)


def test_macd_computation(sample_ohlcv):
    """MACD should return value, signal, histogram."""
    result = compute_indicators(
        sample_ohlcv,
        {"macd": {"fast": 12, "slow": 26, "signal": 9}},
    )
    assert "macd" in result
    macd = result["macd"]
    assert "value" in macd
    assert "signal" in macd
    assert "histogram" in macd


def test_bollinger_computation(sample_ohlcv):
    """Bollinger should return upper > middle > lower."""
    result = compute_indicators(
        sample_ohlcv,
        {"bollinger": {"period": 20, "std_dev": 2.0}},
    )
    assert "bollinger" in result
    bb = result["bollinger"]
    assert "upper" in bb
    assert "middle" in bb
    assert "lower" in bb
    if all(
        bb[k] is not None
        for k in ("upper", "middle", "lower")
    ):
        assert bb["upper"] > bb["middle"] > bb["lower"]


def test_all_indicators(sample_ohlcv):
    """All indicators computed together."""
    config = {
        "rsi": {"period": 14},
        "sma": {"periods": [20, 50]},
        "ema": {"periods": [12, 26]},
        "macd": {
            "fast": 12,
            "slow": 26,
            "signal": 9,
        },
        "bollinger": {"period": 20, "std_dev": 2.0},
    }
    result = compute_indicators(sample_ohlcv, config)
    assert "rsi_14" in result
    assert "sma_20" in result
    assert "sma_50" in result
    assert "ema_12" in result
    assert "ema_26" in result
    assert "macd" in result
    assert "bollinger" in result


def test_empty_config(sample_ohlcv):
    """Empty config should return empty dict."""
    result = compute_indicators(sample_ohlcv, {})
    assert result == {}


def test_indicator_registry():
    """All 5 indicators should be registered."""
    assert "rsi" in INDICATOR_REGISTRY
    assert "sma" in INDICATOR_REGISTRY
    assert "ema" in INDICATOR_REGISTRY
    assert "macd" in INDICATOR_REGISTRY
    assert "bollinger" in INDICATOR_REGISTRY


def test_output_mode_series(sample_ohlcv):
    """Output mode 'series' should return lists instead of scalars."""
    result = compute_indicators(
        sample_ohlcv, 
        {"rsi": {"period": 14}}, 
        output_mode="series"
    )
    assert "rsi_14" in result
    assert isinstance(result["rsi_14"], list)
    assert len(result["rsi_14"]) == len(sample_ohlcv)
