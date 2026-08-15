"""Configuration models and validation."""

from pathlib import Path

import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator

VALID_TIMEFRAMES = {
    "1min", "5min", "15min", "30min", "45min",
    "1h", "2h", "4h", "1day", "1week", "1month"
}


class RsiConfig(BaseModel):
    period: int = 14


class SmaConfig(BaseModel):
    periods: list[int] = [20, 50]


class EmaConfig(BaseModel):
    periods: list[int] = [50, 200]


class MacdConfig(BaseModel):
    fast: int = 12
    slow: int = 26
    signal: int = 9


class BollingerConfig(BaseModel):
    period: int = 20
    std_dev: float = 2.0


class IndicatorsConfig(BaseModel):
    rsi: RsiConfig | None = None
    sma: SmaConfig | None = None
    ema: EmaConfig | None = None
    macd: MacdConfig | None = None
    bollinger: BollingerConfig | None = None


class TickerConfig(BaseModel):
    symbol: str
    exchange: str = "TWELVEDATA"
    timeframe: str = "1h"
    limit: int = 500
    output_mode: str = "latest"
    indicators: IndicatorsConfig = Field(default_factory=IndicatorsConfig)

    @field_validator("timeframe")
    @classmethod
    def validate_timeframe(cls, v: str) -> str:
        if v not in VALID_TIMEFRAMES:
            raise ValueError(f"Invalid timeframe. Must be one of {VALID_TIMEFRAMES}")
        return v

    @field_validator("limit")
    @classmethod
    def validate_limit(cls, v: int) -> int:
        if not (1 <= v <= 5000):
            raise ValueError("Limit must be between 1 and 5000")
        return v

    @field_validator("output_mode")
    @classmethod
    def validate_output_mode(cls, v: str) -> str:
        if v not in {"latest", "series"}:
            raise ValueError("output_mode must be 'latest' or 'series'")
        return v


def load_config(path: Path) -> TickerConfig:
    """Load configuration from a YAML file."""
    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    return TickerConfig(**data)


def validate_config(path: Path) -> list[str]:
    """Validate a YAML configuration file."""
    try:
        load_config(path)
        return []
    except FileNotFoundError as e:
        return [str(e)]
    except ValidationError as e:
        return [f"{err['loc'][0]}: {err['msg']}" for err in e.errors()]
    except Exception as e:
        return [str(e)]
