"""Twelve Data API provider implementation."""
import pandas as pd
import requests

from ticker.providers.base import DataProvider


class TwelveDataProvider(DataProvider):
    """Twelve Data API provider."""

    def __init__(self, api_key: str) -> None:
        """Initialize the Twelve Data provider."""
        self.api_key = api_key
        self.base_url = "https://api.twelvedata.com"

    @property
    def name(self) -> str:
        """Provider name string."""
        return "twelvedata"

    def get_ohlcv(
        self, symbol: str, interval: str, limit: int
    ) -> pd.DataFrame:
        """Get OHLCV data."""
        params = {
            "symbol": symbol,
            "interval": interval,
            "outputsize": limit,
            "apikey": self.api_key,
            "format": "JSON",
        }
        try:
            response = requests.get(
                f"{self.base_url}/time_series",
                params=params,
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Request failed: {e}")

        if data.get("status") == "error":
            raise RuntimeError(data.get("message", "API Error"))

        values = data.get("values", [])
        if not values:
            return pd.DataFrame()

        df = pd.DataFrame(values)
        df["datetime"] = pd.to_datetime(df["datetime"])
        for col in ["open", "high", "low", "close", "volume"]:
            if col not in df.columns:
                df[col] = 0.0
            else:
                df[col] = df[col].astype(float)

        df = df.rename(columns={"datetime": "timestamp"})
        df = df.set_index("timestamp").sort_index()
        return df

    def get_quote(self, symbol: str) -> dict:
        """Get current quote."""
        params = {
            "symbol": symbol,
            "apikey": self.api_key,
        }
        try:
            response = requests.get(
                f"{self.base_url}/quote",
                params=params,
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Request failed: {e}")

        if "status" in data and data["status"] == "error":
            raise RuntimeError(data.get("message", "API Error"))

        return {
            "symbol": data.get("symbol", symbol),
            "price": float(data.get("close", 0.0)),
            "timestamp": data.get("timestamp"),
        }

    def search_symbol(self, query: str) -> list[dict]:
        """Search for a symbol."""
        params = {
            "symbol": query,
            "apikey": self.api_key,
        }
        try:
            response = requests.get(
                f"{self.base_url}/symbol_search",
                params=params,
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Request failed: {e}")

        if data.get("status") == "error":
            raise RuntimeError(data.get("message", "API Error"))

        return data.get("data", [])
