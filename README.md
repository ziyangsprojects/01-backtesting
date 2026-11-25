# Equity Backtesting Framework

A transparent, long-only Python backtesting framework for evaluating multi-asset trading rules with delayed signal execution, drift-aware turnover, transaction costs, and temporal in-sample/out-of-sample reporting.

> **Data disclaimer:** The included demonstration uses deterministic **synthetic prices**, not historical market data. Its results illustrate the software and must not be presented as evidence of real-world alpha or investment performance.

## What this project demonstrates

- Wide close-price data validation and CSV ingestion
- Reproducible synthetic data for testing and demonstrations
- Equal-weighted SMA crossover signals with a long/cash allocation
- One-period signal delay to prevent same-bar look-ahead
- Drift-aware turnover and transaction-cost deductions
- An initially equal-weighted buy-and-hold benchmark
- Total return, annualized return, volatility, Sharpe ratio, and drawdown
- Temporal in-sample/out-of-sample tables and figures
- Sixteen unit and integration tests

## Demo result

Configuration: five synthetic assets, 1,260 business-day prices, 20/100-day SMA crossover, 10 bps transaction costs, and a temporal split at 2021-12-31. The split demonstrates the reporting workflow; no parameter tuning was performed.

| Period | Series | Total return | Annualized return | Sharpe | Max drawdown |
|---|---|---:|---:|---:|---:|
| In sample | Strategy net | -20.93% | -5.52% | -0.32 | -38.32% |
| In sample | Benchmark | -29.79% | -8.19% | -0.59 | -41.80% |
| Out of sample | Strategy net | -11.93% | -13.78% | -1.41 | -13.87% |
| Out of sample | Benchmark | -13.49% | -15.56% | -1.21 | -19.90% |
| Full | Strategy net | -30.37% | -6.99% | -0.45 | -38.87% |
| Full | Benchmark | -39.26% | -9.50% | -0.70 | -43.69% |

Both series lose money in this synthetic sample. The strategy loses less and has a smaller maximum drawdown than the benchmark, but its full-sample annualized volatility is slightly higher. These observations describe this run only; they do not establish a general advantage of SMA crossover strategies.

![Cumulative performance](reports/demo/equity_curves.png)

![Drawdowns](reports/demo/drawdowns.png)

## Quickstart

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m backtesting.cli --config configs/demo.json
```

The command regenerates all tables and figures in `reports/demo/`. Paths in the JSON configuration are resolved relative to the project root.

Run the test suite:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

An editable package installation also works:

```bash
python -m pip install -e .
python -m backtesting.cli --config configs/demo.json
python -m unittest discover -s tests -v
```

## Use your own prices

Create a wide CSV containing adjusted or unadjusted close prices. The choice matters: adjusted prices generally incorporate vendor-specific corporate-action adjustments, while unadjusted prices omit distributions and can create artificial return jumps.

```csv
date,ASSET_A,ASSET_B,ASSET_C
2020-01-02,100.00,50.00,25.00
2020-01-03,101.20,50.40,24.80
2020-01-06,102.10,49.90,25.10
```

Requirements:

- lowercase `date` column,
- one column per asset,
- at least two dates and one asset,
- positive, finite, numeric prices,
- no duplicate dates or missing values.

Save the file as `data/raw/prices.csv`, adjust the split date in `configs/csv_example.json`, then run:

```bash
PYTHONPATH=src python -m backtesting.cli --config configs/csv_example.json
```

Raw and processed data directories are excluded from Git. Do not commit proprietary datasets or credentials.

## Project structure

```text
01-backtesting/
├── configs/
│   ├── demo.json
│   └── csv_example.json
├── docs/
│   ├── architecture.md
│   ├── decisions.md
│   ├── experiments.md
│   └── methodology.md
├── reports/demo/
│   ├── config_snapshot.json
│   ├── daily_results.csv
│   ├── drawdowns.png
│   ├── equity_curves.png
│   ├── executed_weights.csv
│   └── metrics.csv
├── src/backtesting/
│   ├── cli.py
│   ├── data.py
│   ├── engine.py
│   ├── metrics.py
│   ├── reporting.py
│   └── strategy.py
├── tests/
├── CV_BULLETS.md
├── INTERVIEW_PREP.md
├── LEARNING_NOTES.md
├── pyproject.toml
└── requirements.txt
```

## Important limitations

- Close-to-close execution is idealized; a signal based on a closing price assumes execution at that same close for the next return interval.
- Transaction costs are proportional to traded asset weight. Bid-ask spreads, nonlinear market impact, borrow constraints, taxes, and minimum trade sizes are not modeled.
- The final portfolio is not liquidated.
- The strategy is daily rebalanced to its target weights; the benchmark is initially equal-weighted and then left to drift.
- There is no explicit dividend, delisting, survivorship-bias, corporate-action, or point-in-time universe handling.
- The additive cost model deducts `cost_rate × turnover` from each period's gross return and is an approximation, not a full cash ledger.
- A temporal split alone is not a complete validation protocol. Parameter selection, multiple testing, and repeated inspection of the holdout can still cause overfitting.
- Synthetic prices simplify market behavior and cannot establish investability or capacity.

See [the methodology](docs/methodology.md), [design decisions](docs/decisions.md), and [experiment notes](docs/experiments.md) for details.

## Next extensions

1. Point-in-time real market data with explicit corporate-action handling.
2. Open-price execution and separate slippage/spread models.
3. Walk-forward parameter selection with a final untouched test period.
4. Additional benchmarks and sensitivity analysis across costs and parameters.
5. Position caps, volatility targeting, and portfolio constraints.

This repository is educational research software, not investment advice.
