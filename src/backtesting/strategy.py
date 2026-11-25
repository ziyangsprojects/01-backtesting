"""Trading strategies that map close prices to target portfolio weights."""

import numpy as np
import pandas as pd

from .data import validate_prices


def sma_crossover_weights(
    prices: pd.DataFrame,
    fast_window: int = 20,
    slow_window: int = 100,
) -> pd.DataFrame:
    """Create equal-weighted long/cash positions from an SMA crossover signal.

    An asset is active when its fast simple moving average exceeds its slow
    simple moving average. Active assets receive equal weight; inactive assets
    and periods without an established slow average receive zero weight.
    """
    if fast_window < 1 or slow_window < 2:
        raise ValueError("fast_window must be positive and slow_window at least two")
    if fast_window >= slow_window:
        raise ValueError("fast_window must be smaller than slow_window")

    validated = validate_prices(prices)
    fast_average = validated.rolling(fast_window, min_periods=fast_window).mean()
    slow_average = validated.rolling(slow_window, min_periods=slow_window).mean()

    signals = (fast_average > slow_average).astype(float)
    signals = signals.where(slow_average.notna(), 0.0)
    active_assets = signals.sum(axis=1)
    weights = signals.div(active_assets.replace(0.0, np.nan), axis=0).fillna(0.0)
    weights.index.name = validated.index.name
    return weights
