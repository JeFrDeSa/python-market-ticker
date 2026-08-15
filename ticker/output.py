"""Output formatting utilities."""

import json
import math
from typing import Any


def _sanitize_floats(obj: Any, precision: int = 6) -> Any:
    """Recursively sanitize floats, replacing NaNs with None and rounding."""
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return round(obj, precision)
    elif isinstance(obj, dict):
        return {k: _sanitize_floats(v, precision) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_sanitize_floats(v, precision) for v in obj]
    return obj


def format_result(
    symbol: str,
    exchange: str,
    timeframe: str,
    data: dict,
    indicators: dict,
    provider: str
) -> str:
    """Format a successful result as JSON."""
    result = {
        "symbol": symbol,
        "exchange": exchange,
        "timeframe": timeframe,
        "provider": provider,
        "data": _sanitize_floats(data, precision=6),
        "indicators": _sanitize_floats(indicators, precision=2)
    }
    return json.dumps(result, indent=2, sort_keys=False)


def format_error(error_code: str, message: str) -> str:
    """Format an error as JSON."""
    error = {
        "error": error_code,
        "message": message
    }
    return json.dumps(error, indent=2, sort_keys=False)
