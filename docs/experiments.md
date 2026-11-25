# Experiment Notes

## Objective

The included run is a **software demonstration**, not an empirical market study. It verifies that the complete pipeline can transform prices into signals, delayed portfolio positions, costs, benchmarks, performance tables, and figures.

## Configuration

| Setting | Value |
|---|---|
| Data | Five deterministic synthetic assets |
| Random seed | 7 |
| Price observations | 1,260 business days per asset |
| Return observations | 1,259 |
| Start date | 2018-01-02 |
| Fast SMA | 20 observations |
| Slow SMA | 100 observations |
| Allocation | Equal weight across active assets, otherwise cash |
| Transaction costs | 10 bps times one-way asset turnover |
| Temporal split | 2021-12-31 |
| Annualization | 252 |

No parameter search or seed selection was performed. The exact configuration is stored in `reports/demo/config_snapshot.json`.

## Results

| Series | Period | Observations | Total return | Annualized return | Annualized volatility | Sharpe | Max drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Strategy net | In sample | 1,043 | -20.93% | -5.52% | 14.58% | -0.32 | -38.32% |
| Benchmark | In sample | 1,043 | -29.79% | -8.19% | 12.99% | -0.59 | -41.80% |
| Strategy net | Out of sample | 216 | -11.93% | -13.78% | 10.12% | -1.41 | -13.87% |
| Benchmark | Out of sample | 216 | -13.49% | -15.56% | 13.22% | -1.21 | -19.90% |
| Strategy net | Full | 1,259 | -30.37% | -6.99% | 13.91% | -0.45 | -38.87% |
| Benchmark | Full | 1,259 | -39.26% | -9.50% | 13.02% | -0.70 | -43.69% |

For the strategy, arithmetic daily cost deductions sum to approximately 5.88 percentage points over the full run. This is a sum of return deductions, not an independently compounded cost-attribution figure.

## Interpretation

1. Both the strategy and benchmark lose money in this synthetic sample.
2. The strategy loses less than the benchmark in all three reported windows.
3. The strategy's maximum drawdown is smaller in all three windows.
4. Full-sample annualized volatility is slightly higher for the strategy, so it would be incorrect to claim that every risk measure improves.
5. The out-of-sample Sharpe ratio is worse for the strategy than for the benchmark despite its smaller loss and drawdown. Different measures capture different aspects of the path.
6. Transaction costs matter: their cumulative effect should be examined alongside gross returns and turnover.

## What cannot be concluded

- That SMA crossover works or fails generally in real equity markets.
- That the strategy has positive expected returns.
- That the synthetic out-of-sample period proves real predictive power.
- That the modeled transaction costs represent executable real-market costs.
- That one fixed split and one parameter pair constitute robust validation.

## Useful follow-up experiments

1. Run fixed-parameter sensitivity tables for several cost assumptions without selecting the best result afterward.
2. Compare gross and net performance to isolate cost drag.
3. Use real point-in-time data and include delisted securities where appropriate.
4. Add open-price execution and spread/slippage models.
5. Define a training-only parameter-selection rule, use walk-forward validation, and reserve a final untouched test period.
6. Compare against a volatility-matched benchmark and a daily rebalanced equal-weight allocation to separate allocation effects from market exposure.
