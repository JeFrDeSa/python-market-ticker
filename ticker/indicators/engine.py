"""Indicator implementations and calculation engine."""
import math

import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.volatility import BollingerBands

from ticker.indicators.base import Indicator, get_indicator, register_indicator


@register_indicator("rsi")
class RsiIndicator(Indicator):
    """Relative Strength Index (RSI)."""

    @property
    def name(self) -> str:
        return "rsi"

    def compute(self, df: pd.DataFrame, period: int = 14) -> dict:
        rsi = RSIIndicator(close=df["close"], window=period)
        return {f"rsi_{period}": rsi.rsi()}


@register_indicator("sma")
class SmaIndicator(Indicator):
    """Simple Moving Average (SMA)."""

    @property
    def name(self) -> str:
        return "sma"

    def compute(self, df: pd.DataFrame, periods: list[int] = None) -> dict:
        if periods is None:
            periods = [20, 50]
        res = {}
        for p in periods:
            sma = SMAIndicator(close=df["close"], window=p)
            res[f"sma_{p}"] = sma.sma_indicator()
        return res


@register_indicator("ema")
class EmaIndicator(Indicator):
    """Exponential Moving Average (EMA)."""

    @property
    def name(self) -> str:
        return "ema"

    def compute(self, df: pd.DataFrame, periods: list[int] = None) -> dict:
        if periods is None:
            periods = [50, 200]
        res = {}
        for p in periods:
            ema = EMAIndicator(close=df["close"], window=p)
            res[f"ema_{p}"] = ema.ema_indicator()
        return res


@register_indicator("macd")
class MacdIndicator(Indicator):
    """Moving Average Convergence Divergence (MACD)."""

    @property
    def name(self) -> str:
        return "macd"

    def compute(
        self, df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9
    ) -> dict:
        macd = MACD(
            close=df["close"],
            window_slow=slow,
            window_fast=fast,
            window_sign=signal,
        )
        return {
            "macd": {
                "value": macd.macd(),
                "signal": macd.macd_signal(),
                "histogram": macd.macd_diff(),
            }
        }


@register_indicator("bollinger")
class BollingerIndicator(Indicator):
    """Bollinger Bands."""

    @property
    def name(self) -> str:
        return "bollinger"

    def compute(
        self, df: pd.DataFrame, period: int = 20, std_dev: float = 2.0
    ) -> dict:
        bb = BollingerBands(
            close=df["close"], window=period, window_dev=std_dev
        )
        return {
            "bollinger": {
                "upper": bb.bollinger_hband(),
                "middle": bb.bollinger_mavg(),
                "lower": bb.bollinger_lband(),
            }
        }


def _clean_value(val, precision: int = 2) -> float | None | list:
    if isinstance(val, pd.Series):
        val = val.tolist()
    if isinstance(val, list):
        return [_clean_value(v, precision) for v in val]
    if pd.isna(val) or math.isnan(val):
        return None
    return round(float(val), precision)


def _clean_dict(d: dict, precision: int = 2) -> dict:
    cleaned = {}
    for k, v in d.items():
        if isinstance(v, dict):
            cleaned[k] = _clean_dict(v, precision)
        else:
            cleaned[k] = _clean_value(v, precision)
    return cleaned


def _extract_mode(d: dict, mode: str) -> dict:
    """Extract either the latest scalar or the full series list from dict of Series."""
    result = {}
    for k, v in d.items():
        if isinstance(v, dict):
            result[k] = _extract_mode(v, mode)
        elif isinstance(v, pd.Series):
            if mode == "latest":
                result[k] = v.iloc[-1]
            else:
                result[k] = v.tolist()
        else:
            result[k] = v
    return result


def compute_indicators(
    df: pd.DataFrame,
    indicators_config: dict,
    output_mode: str = "latest",
) -> dict:
    """Compute indicators for the given dataframe."""
    results = {}
    for name, params in indicators_config.items():
        indicator_cls = get_indicator(name)
        indicator = indicator_cls()
        res = indicator.compute(df, **params)
        results.update(res)

    extracted = _extract_mode(results, output_mode)
    return _clean_dict(extracted, precision=2)
