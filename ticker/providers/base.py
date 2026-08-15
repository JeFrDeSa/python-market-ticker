"""Base class for data providers."""
from abc import ABC, abstractmethod

import pandas as pd


class DataProvider(ABC):
    """Abstract base class for data providers."""

    @abstractmethod
    def get_ohlcv(
        self, symbol: str, interval: str, limit: int
    ) -> pd.DataFrame:
        """Get OHLCV data.
        
        Returns DataFrame with columns: timestamp (datetime index),
        open, high, low, close, volume (all float).
        """
        pass

    @abstractmethod
    def get_quote(self, symbol: str) -> dict:
        """Get current quote.
        
        Returns dict with keys: symbol, price, timestamp.
        """
        pass

    @abstractmethod
    def search_symbol(self, query: str) -> list[dict]:
        """Search for a symbol.
        
        Returns list of dicts with keys: symbol, name, exchange, type.
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name string."""
        pass
