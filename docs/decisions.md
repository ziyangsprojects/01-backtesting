# Design Decisions

## 1. Use a wide price matrix

**Decision:** Dates are rows and assets are columns.

**Rationale:** pandas rolling operations and cross-asset allocation become concise and explicit. The format also makes alignment requirements easy to test.

**Trade-off:** Very large universes with changing membership require additional point-in-time universe data and more specialized storage.

## 2. Separate signals from portfolio accounting

**Decision:** The strategy emits target weights; the engine calculates returns and costs.

**Rationale:** A backtest should be reusable across strategies. Keeping execution and accounting out of signal code reduces hidden assumptions.

**Trade-off:** The interface is more structured than a single notebook but easier to audit and extend.

## 3. Delay every target by one period

**Decision:** A target computed at close \(t\) earns the return ending at close \(t+1\).

**Rationale:** This prevents same-bar look-ahead and makes the timing convention testable.

**Trade-off:** Close-based execution is still idealized. Open-to-open or intraday data would support a more detailed execution model.

## 4. Include weight drift in turnover

**Decision:** The next rebalance compares target weights with holdings drifted by realized asset returns.

**Rationale:** Comparing only consecutive target matrices would miss trades required to restore target allocations after relative price movements.

**Trade-off:** The engine uses an explicit daily loop, which is less vectorized but clearer and still fast for this project.

## 5. Use additive transaction-cost deductions

**Decision:** Net return equals gross return minus cost rate times asset turnover.

**Rationale:** The approximation is transparent and easy to test.

**Trade-off:** It is not a full cash ledger and should be replaced for high-turnover, high-cost, or leveraged strategies.

## 6. Keep the demo synthetic and deterministic

**Decision:** The committed run uses five synthetic price series generated from seed 7.

**Rationale:** Anyone can reproduce the outputs without a data vendor, network access, license, or changing historical download. Synthetic data also prevents accidental claims of real alpha.

**Trade-off:** The demonstration cannot validate empirical profitability. Real-data support exists through CSV ingestion, but point-in-time real-world research remains a separate step.

## 7. Do not optimize the demo parameters

**Decision:** Use a fixed 20/100 SMA pair and one fixed temporal split.

**Rationale:** The project primarily demonstrates backtesting mechanics. Avoiding optimization keeps the evaluation simple and avoids selecting the most attractive random result.

**Trade-off:** The split is not a substitute for walk-forward research or a final untouched holdout.

## 8. Preserve negative demo results

**Decision:** Do not search for a seed that produces attractive performance.

**Rationale:** Negative results are valid outputs. Selecting a seed for presentation would undermine the research lesson and misrepresent the demonstration.

## 9. Use standard-library unit tests

**Decision:** Use `unittest` rather than adding a separate test dependency.

**Rationale:** The suite runs in a minimal Python environment and still covers core accounting and integration behavior.

## 10. Store a configuration snapshot with results

**Decision:** Every run copies its JSON configuration into the output directory.

**Rationale:** Tables and figures remain interpretable and reproducible even if the main configuration is edited later.
