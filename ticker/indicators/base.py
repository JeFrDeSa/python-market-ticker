"""Base class and registry for indicators."""
from abc import ABC, abstractmethod
from collections.abc import Callable

import pandas as pd


class Indicator(ABC):
    """Abstract base class for indicators."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Indicator name string."""
        pass

    @abstractmethod
    def compute(self, df: pd.DataFrame, **params) -> dict:
        """Compute the indicator values."""
        pass


INDICATOR_REGISTRY: dict[str, type[Indicator]] = {}


def register_indicator(name: str) -> Callable:
    """Decorator to register an indicator class."""
    def decorator(cls: type[Indicator]) -> type[Indicator]:
        INDICATOR_REGISTRY[name] = cls
        return cls
    return decorator


def get_indicator(name: str) -> type[Indicator]:
    """Look up an indicator from the registry."""
    if name not in INDICATOR_REGISTRY:
        raise KeyError(f"Indicator '{name}' not found.")
    return INDICATOR_REGISTRY[name]
