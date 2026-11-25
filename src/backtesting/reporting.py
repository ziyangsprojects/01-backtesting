"""Deterministic figures for backtest reports."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from .metrics import drawdown_series, equity_curve


def save_equity_figure(
    return_series: dict[str, pd.Series],
    path: str | Path,
    in_sample_end: str | None = None,
) -> None:
    """Save cumulative growth-of-one curves for one or more return series."""
    figure, axis = plt.subplots(figsize=(11, 6))
    for label, returns in return_series.items():
        curve = equity_curve(returns)
        axis.plot(curve.index, curve.values, label=label, linewidth=1.5)
    if in_sample_end is not None:
        split = pd.Timestamp(in_sample_end)
        axis.axvline(split, color="black", linestyle="--", linewidth=1.0, label="IS / OOS split")
    axis.set_title("Cumulative performance (growth of 1.0)")
    axis.set_ylabel("Portfolio value")
    axis.grid(alpha=0.25)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=160)
    plt.close(figure)


def save_drawdown_figure(
    return_series: dict[str, pd.Series],
    path: str | Path,
    in_sample_end: str | None = None,
) -> None:
    """Save drawdown curves for one or more return series."""
    figure, axis = plt.subplots(figsize=(11, 6))
    for label, returns in return_series.items():
        drawdowns = drawdown_series(returns)
        axis.plot(drawdowns.index, drawdowns.values, label=label, linewidth=1.3)
    if in_sample_end is not None:
        split = pd.Timestamp(in_sample_end)
        axis.axvline(split, color="black", linestyle="--", linewidth=1.0, label="IS / OOS split")
    axis.set_title("Drawdowns from prior portfolio peaks")
    axis.set_ylabel("Drawdown")
    axis.grid(alpha=0.25)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=160)
    plt.close(figure)
