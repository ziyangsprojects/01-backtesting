"""Price data loading, validation, and synthetic demo data generation."""

from pathlib import Path

import numpy as np
import pandas as pd


def validate_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Return a validated, sorted copy of a wide close-price DataFrame.

    The expected format is one row per trading date and one column per asset.
    Missing, duplicated, non-finite, or non-positive observations are rejected
    rather than silently repaired.
    """
    if not isinstance(prices, pd.DataFrame):
        raise TypeError("prices must be a pandas DataFrame")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise TypeError("prices index must be a pandas DatetimeIndex")
    if prices.shape[0] < 2 or prices.shape[1] < 1:
        raise ValueError("prices need at least two rows and one asset column")
    if prices.index.has_duplicates:
        raise ValueError("prices contain duplicate dates")
    if prices.index.hasnans:
        raise ValueError("prices contain missing dates")
    if prices.columns.has_duplicates:
        raise ValueError("prices contain duplicate asset columns")

    validated = prices.sort_index().copy()
    try:
        validated = validated.astype(float)
    except (TypeError, ValueError) as exc:
        raise ValueError("all prices must be numeric") from exc

    values = validated.to_numpy()
    if not np.isfinite(values).all():
        raise ValueError("prices contain missing or infinite values")
    if (values <= 0).any():
        raise ValueError("prices must be strictly positive")
    return validated


def load_price_csv(path: str | Path) -> pd.DataFrame:
    """Load wide close prices from a CSV with a `date` column."""
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"price file not found: {csv_path}")
    frame = pd.read_csv(csv_path)
    if "date" not in frame.columns:
        raise ValueError("CSV must contain a 'date' column")
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    return validate_prices(frame.set_index("date"))


def generate_synthetic_prices(
    seed: int = 7,
    n_assets: int = 5,
    n_periods: int = 1260,
    start_date: str = "2018-01-02",
) -> pd.DataFrame:
    """Generate reproducible synthetic close prices for software demonstrations.

    Returns contain a common market shock and asset-specific shocks. The data
    are not historical market observations and must not be used to support
    claims about real-world strategy profitability.
    """
    if n_assets < 1:
        raise ValueError("n_assets must be positive")
    if n_periods < 2:
        raise ValueError("n_periods must be at least two")

    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start=start_date, periods=n_periods)
    columns = [f"ASSET_{chr(65 + index)}" for index in range(n_assets)]

    market_shocks = rng.normal(0.0, 0.008, size=(n_periods, 1))
    idiosyncratic_shocks = rng.normal(0.0, 0.010, size=(n_periods, n_assets))
    daily_drifts = rng.uniform(-0.00005, 0.00035, size=(1, n_assets))
    betas = rng.uniform(0.7, 1.3, size=(1, n_assets))

    log_returns = daily_drifts + betas * market_shocks + idiosyncratic_shocks
    price_levels = 100.0 * np.exp(np.cumsum(log_returns, axis=0))
    prices = pd.DataFrame(price_levels, index=dates, columns=columns)
    return validate_prices(prices)
