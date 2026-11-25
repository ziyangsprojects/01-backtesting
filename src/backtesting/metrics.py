"""Return-based performance measurement without external dependencies."""

import numpy as np
import pandas as pd


def equity_curve(returns: pd.Series) -> pd.Series:
    """Convert simple periodic returns into a growth-of-one series."""
    clean_returns = returns.dropna().astype(float)
    curve = (1.0 + clean_returns).cumprod()
    curve.name = "equity"
    return curve


def drawdown_series(returns: pd.Series) -> pd.Series:
    """Calculate drawdowns relative to prior peaks, including initial capital."""
    curve = equity_curve(returns)
    running_peak = curve.cummax().clip(lower=1.0)
    drawdowns = curve.div(running_peak).sub(1.0)
    drawdowns.name = "drawdown"
    return drawdowns


def performance_summary(returns: pd.Series, annualization: int = 252) -> dict[str, float]:
    """Calculate common performance statistics from simple periodic returns.

    The Sharpe ratio uses a zero risk-free rate and no degrees-of-freedom
    adjustment beyond pandas' sample standard deviation.
    """
    if annualization < 1:
        raise ValueError("annualization must be positive")
    clean_returns = returns.dropna().astype(float)
    if clean_returns.empty:
        raise ValueError("cannot summarize an empty return series")

    observations = len(clean_returns)
    final_wealth = float((1.0 + clean_returns).prod())
    total_return = final_wealth - 1.0
    annualized_return = final_wealth ** (annualization / observations) - 1.0
    annualized_volatility = float(clean_returns.std(ddof=1) * np.sqrt(annualization))
    daily_std = float(clean_returns.std(ddof=1))
    sharpe_ratio = (
        float(clean_returns.mean() / daily_std * np.sqrt(annualization))
        if daily_std > 0
        else float("nan")
    )
    max_drawdown = float(drawdown_series(clean_returns).min())

    return {
        "observations": float(observations),
        "total_return": total_return,
        "annualized_return": annualized_return,
        "annualized_volatility": annualized_volatility,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown,
    }
