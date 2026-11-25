"""Run a configured backtest and persist its tables and figures."""

import argparse
import json
from pathlib import Path

import pandas as pd

from .data import generate_synthetic_prices, load_price_csv
from .engine import buy_and_hold_benchmark, run_backtest
from .metrics import performance_summary
from .reporting import save_drawdown_figure, save_equity_figure
from .strategy import sma_crossover_weights

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _resolve_project_path(path: str) -> Path:
    candidate = Path(path)
    return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate


def _load_prices(data_config: dict) -> pd.DataFrame:
    source = data_config["source"]
    if source == "synthetic":
        return generate_synthetic_prices(
            seed=data_config.get("seed", 7),
            n_assets=data_config.get("n_assets", 5),
            n_periods=data_config.get("n_periods", 1260),
            start_date=data_config.get("start_date", "2018-01-02"),
        )
    if source == "csv":
        return load_price_csv(_resolve_project_path(data_config["path"]))
    raise ValueError(f"unsupported data source: {source}")


def _period_slices(
    returns: pd.Series,
    in_sample_end: str,
) -> dict[str, pd.Series]:
    split = pd.Timestamp(in_sample_end)
    periods = {
        "in_sample": returns.loc[returns.index <= split],
        "out_of_sample": returns.loc[returns.index > split],
        "full": returns,
    }
    if periods["in_sample"].empty or periods["out_of_sample"].empty:
        raise ValueError("in_sample_end must leave non-empty in-sample and out-of-sample periods")
    return periods


def _metrics_table(
    result,
    benchmark_returns: pd.Series,
    annualization: int,
    in_sample_end: str,
) -> pd.DataFrame:
    records: list[dict] = []
    strategy_periods = _period_slices(result.net_returns, in_sample_end)
    benchmark_periods = _period_slices(benchmark_returns, in_sample_end)
    turnover_periods = _period_slices(result.turnover, in_sample_end)
    cost_periods = _period_slices(result.transaction_costs, in_sample_end)

    for period in ("in_sample", "out_of_sample", "full"):
        for series_name, periods in (
            ("strategy_net", strategy_periods),
            ("benchmark", benchmark_periods),
        ):
            record = {
                "series": series_name,
                "period": period,
                **performance_summary(periods[period], annualization),
                "average_daily_turnover": float("nan"),
                "total_transaction_cost": float("nan"),
            }
            if series_name == "strategy_net":
                record["average_daily_turnover"] = float(turnover_periods[period].mean())
                record["total_transaction_cost"] = float(cost_periods[period].sum())
            records.append(record)

    return pd.DataFrame.from_records(records).set_index(["series", "period"])


def run_from_config(config_path: str | Path) -> Path:
    """Execute the configured analysis and return its output directory."""
    config_path = Path(config_path).resolve()
    with config_path.open(encoding="utf-8") as handle:
        config = json.load(handle)

    prices = _load_prices(config["data"])
    strategy_config = config["strategy"]
    backtest_config = config["backtest"]
    in_sample_end = config["evaluation"]["in_sample_end"]

    target_weights = sma_crossover_weights(prices, **strategy_config)
    result = run_backtest(
        prices,
        target_weights,
        transaction_cost_bps=backtest_config.get("transaction_cost_bps", 10.0),
    )
    benchmark_returns = buy_and_hold_benchmark(prices)

    output_dir = _resolve_project_path(config["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)

    daily_results = pd.concat(
        [
            result.gross_returns,
            result.net_returns,
            result.transaction_costs,
            result.turnover,
            benchmark_returns,
        ],
        axis=1,
    )
    daily_results.index.name = "date"
    daily_results.to_csv(output_dir / "daily_results.csv", float_format="%.10f")

    executed_weights = result.executed_weights.copy()
    executed_weights.index.name = "date"
    executed_weights.to_csv(output_dir / "executed_weights.csv", float_format="%.10f")

    metrics = _metrics_table(
        result,
        benchmark_returns,
        backtest_config.get("annualization", 252),
        in_sample_end,
    )
    metrics.to_csv(output_dir / "metrics.csv", float_format="%.10f")

    with (output_dir / "config_snapshot.json").open("w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")

    figure_series = {
        "Strategy net": result.net_returns,
        "Equal-weight buy & hold": benchmark_returns,
    }
    save_equity_figure(
        figure_series,
        output_dir / "equity_curves.png",
        in_sample_end,
    )
    save_drawdown_figure(
        figure_series,
        output_dir / "drawdowns.png",
        in_sample_end,
    )

    print(metrics[["total_return", "annualized_return", "sharpe_ratio", "max_drawdown"]].round(4))
    print(f"\nSaved analysis to: {output_dir}")
    return output_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="path to a JSON run configuration")
    arguments = parser.parse_args()
    run_from_config(arguments.config)


if __name__ == "__main__":
    main()
