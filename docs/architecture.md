# Code Architecture

## Data flow

```text
JSON configuration
        │
        ▼
┌──────────────────┐
│ data.py          │  CSV ingestion or deterministic synthetic prices
│ validation       │  sorted, positive, finite, complete price matrix
└────────┬─────────┘
         ▼
┌──────────────────┐
│ strategy.py      │  SMA indicators and equal-weighted target allocation
└────────┬─────────┘
         ▼
┌──────────────────┐
│ engine.py        │  delayed execution, asset returns, portfolio drift,
│                  │  turnover, transaction costs, buy-and-hold benchmark
└────────┬─────────┘
         ▼
┌──────────────────┐
│ metrics.py       │  compounding, annualization, Sharpe, drawdown
└────────┬─────────┘
         ▼
┌──────────────────┐
│ reporting.py     │  equity and drawdown figures
│ cli.py           │  orchestration and CSV/JSON persistence
└──────────────────┘
```

## Module responsibilities

### `data.py`

Owns input contracts. `validate_prices` establishes the canonical wide `DataFrame` format. `load_price_csv` converts files into that format. `generate_synthetic_prices` creates a reproducible common-market-plus-idiosyncratic-shock dataset for demonstrations and integration tests.

### `strategy.py`

Contains only signal and target-allocation logic. It does not calculate portfolio returns. This separation allows another strategy to be inserted without rewriting the accounting engine.

### `engine.py`

Owns portfolio accounting. `run_backtest` checks allocation constraints, delays targets by one period, calculates asset and portfolio returns, drifts holdings, and derives turnover and costs. `BacktestResult` keeps the important intermediate series visible rather than returning only a final performance number.

### `metrics.py`

Contains return-based statistics independent of any particular strategy. Drawdown explicitly considers initial capital so an immediate loss is not hidden.

### `reporting.py`

Creates deterministic noninteractive PNG figures. Matplotlib uses the `Agg` backend so the command-line run works without a display server.

### `cli.py`

Loads JSON configuration, resolves paths relative to the project root, orchestrates the run, creates temporal evaluation tables, and writes a configuration snapshot next to the outputs.

## Important data structures

- **Prices:** `DataFrame` with `DatetimeIndex`, one column per asset.
- **Target weights:** `DataFrame` with exactly the same dates and assets as prices. Rows sum to between zero and one.
- **Executed weights:** weights earning each day's return, after the one-period delay.
- **Return series:** `Series` indexed by the date on which each close-to-close return ends.
- **BacktestResult:** groups gross returns, net returns, costs, turnover, and executed weights.

## Extension points

A new strategy only needs to return a valid target-weight matrix. A different benchmark can be added beside `buy_and_hold_benchmark`. More realistic execution should be implemented in the engine rather than hidden inside performance metrics.

## Testing strategy

Unit tests isolate data validation, timing, costs, drift, allocation constraints, and performance calculations. The integration test runs the complete CLI in a temporary directory and verifies that every CSV, JSON, and PNG artifact is produced and nonempty.
