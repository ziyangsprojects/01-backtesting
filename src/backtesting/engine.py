"""Long-only, close-to-close portfolio backtesting engine."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import validate_prices


@dataclass(frozen=True)
class BacktestResult:
    """Daily backtest outputs indexed by the date on which returns are realized."""

    gross_returns: pd.Series
    net_returns: pd.Series
    transaction_costs: pd.Series
    turnover: pd.Series
    executed_weights: pd.DataFrame


def _validate_target_weights(
    prices: pd.DataFrame,
    target_weights: pd.DataFrame,
) -> pd.DataFrame:
    if not isinstance(target_weights, pd.DataFrame):
        raise TypeError("target_weights must be a pandas DataFrame")
    if not target_weights.index.equals(prices.index):
        raise ValueError("target_weights index must exactly match prices index")
    if set(target_weights.columns) != set(prices.columns):
        raise ValueError("target_weights columns must match prices columns")

    weights = target_weights.loc[:, prices.columns].astype(float)
    values = weights.to_numpy()
    if not np.isfinite(values).all():
        raise ValueError("target_weights contain missing or infinite values")
    if (values < 0).any():
        raise ValueError("this engine supports long-only weights only")
    if (weights.sum(axis=1) > 1.0 + 1e-10).any():
        raise ValueError("target weights cannot exceed 100% invested capital")
    return weights


def buy_and_hold_benchmark(prices: pd.DataFrame) -> pd.Series:
    """Return an initially equal-weighted buy-and-hold benchmark, before costs."""
    validated = validate_prices(prices)
    normalized_prices = validated.div(validated.iloc[0])
    portfolio_value = normalized_prices.mean(axis=1)
    benchmark_returns = portfolio_value.pct_change(fill_method=None).iloc[1:]
    benchmark_returns.name = "benchmark_return"
    return benchmark_returns


def run_backtest(
    prices: pd.DataFrame,
    target_weights: pd.DataFrame,
    transaction_cost_bps: float = 10.0,
) -> BacktestResult:
    """Backtest close-to-close returns with one-period signal delay and costs.

    Target weights computed at close t become the starting weights for the
    close-to-close return ending at t+1. The engine accounts for weight drift
    caused by asset returns before calculating turnover for the next rebalance.
    Costs are modeled as a simple additive return deduction:

        net return = gross return - cost_rate * one-way asset turnover

    The final portfolio is not liquidated. No borrowing, shorting, dividends,
    taxes, market impact, or intraday execution effects are modeled.
    """
    validated_prices = validate_prices(prices)
    weights = _validate_target_weights(validated_prices, target_weights)
    if not np.isfinite(transaction_cost_bps) or transaction_cost_bps < 0:
        raise ValueError("transaction_cost_bps must be finite and non-negative")

    asset_returns = validated_prices.pct_change(fill_method=None).iloc[1:]
    return_dates = asset_returns.index
    assets = validated_prices.columns
    cost_rate = float(transaction_cost_bps) / 10_000.0

    gross_values = np.empty(len(return_dates))
    cost_values = np.empty(len(return_dates))
    turnover_values = np.empty(len(return_dates))
    executed_values = np.empty((len(return_dates), len(assets)))

    # At the first close, the portfolio moves from cash to its first target.
    pending_turnover = float(weights.iloc[0].abs().sum())

    for position, date in enumerate(return_dates):
        start_weights = weights.iloc[position].to_numpy(dtype=float)
        period_asset_returns = asset_returns.loc[date].to_numpy(dtype=float)

        gross_return = float(np.dot(start_weights, period_asset_returns))
        transaction_cost = cost_rate * pending_turnover

        executed_values[position] = start_weights
        gross_values[position] = gross_return
        turnover_values[position] = pending_turnover
        cost_values[position] = transaction_cost

        # Drift the holdings to the current close before the next target trade.
        drifted_weights = start_weights * (1.0 + period_asset_returns)
        drifted_weights /= 1.0 + gross_return
        next_target = weights.iloc[position + 1].to_numpy(dtype=float)
        pending_turnover = float(np.abs(next_target - drifted_weights).sum())

    gross_returns = pd.Series(gross_values, index=return_dates, name="gross_return")
    net_returns = pd.Series(
        gross_values - cost_values,
        index=return_dates,
        name="net_return",
    )
    transaction_costs = pd.Series(
        cost_values,
        index=return_dates,
        name="transaction_cost",
    )
    turnover = pd.Series(turnover_values, index=return_dates, name="turnover")
    executed_weights = pd.DataFrame(
        executed_values,
        index=return_dates,
        columns=assets,
    )
    return BacktestResult(
        gross_returns=gross_returns,
        net_returns=net_returns,
        transaction_costs=transaction_costs,
        turnover=turnover,
        executed_weights=executed_weights,
    )
