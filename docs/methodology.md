# Methodology

## 1. Input data and returns

Prices are represented by a wide matrix \(P_{i,t}\), where \(i\) identifies an asset and \(t\) a trading date. The engine calculates simple close-to-close returns:

\[
r_{i,t} = \frac{P_{i,t}}{P_{i,t-1}} - 1.
\]

The implementation rejects missing, duplicated, infinite, or non-positive prices instead of silently filling them. This makes data problems visible, although a production research pipeline would need explicit corporate-action and point-in-time universe handling.

## 2. SMA crossover target weights

For each asset, the strategy computes fast and slow simple moving averages:

\[
SMA^{fast}_{i,t} = \frac{1}{f}\sum_{k=0}^{f-1}P_{i,t-k},
\qquad
SMA^{slow}_{i,t} = \frac{1}{s}\sum_{k=0}^{s-1}P_{i,t-k},
\]

with \(f < s\). The default configuration uses \(f=20\) and \(s=100\). An asset is active if its fast average exceeds its slow average and the slow average is fully established.

If \(N_t\) assets are active, each receives target weight \(1/N_t\). All other assets receive zero. If no asset is active, the portfolio is entirely in cash:

\[
w_{i,t} =
\begin{cases}
1/N_t, & SMA^{fast}_{i,t} > SMA^{slow}_{i,t},\\
0, & \text{otherwise}.
\end{cases}
\]

This is a long-only, long/cash rule. It does not short assets or use leverage.

## 3. Timing and look-ahead prevention

Target weights calculated with information at close \(t\) become starting weights for the return ending at close \(t+1\). Therefore, the return at \(t\) never uses a target calculated from the same period's closing price:

\[
R^{gross}_t = \sum_i w_{i,t-1}r_{i,t}.
\]

This one-period delay prevents direct same-bar look-ahead. It does not eliminate all execution concerns: using a closing price to calculate a signal and assuming a trade at that same close remains an idealization.

## 4. Portfolio drift and turnover

After returns are realized, risky-asset weights drift. Before the next rebalance, the weight of asset \(i\) is:

\[
\widetilde{w}_{i,t} =
\frac{w_{i,t-1}(1+r_{i,t})}{1+R^{gross}_t}.
\]

The next target trade is compared with these drifted weights, not merely with the previous target. One-way asset turnover is:

\[
T_{t+1} = \sum_i |w_{i,t}-\widetilde{w}_{i,t}|.
\]

Initial entry from cash has turnover \(\sum_i |w_{i,0}|\). Final liquidation is not charged because it occurs after the modeled return sample.

## 5. Transaction costs

With a cost rate \(c\) expressed as a decimal, the demo uses 10 basis points, so \(c=10/10{,}000=0.001\). The return deduction is:

\[
C_t = cT_t,
\qquad
R^{net}_t = R^{gross}_t-C_t.
\]

This additive model is transparent and adequate for a small educational project. It is not a complete cash accounting system and omits spread variation, nonlinear market impact, taxes, and other execution effects. `total_transaction_cost` in the report is the arithmetic sum of daily return deductions, not a compounded performance attribution.

## 6. Benchmark

The benchmark invests equal initial notional amounts in all assets and does not rebalance:

\[
B_t = \frac{1}{N}\sum_i\frac{P_{i,t}}{P_{i,0}}.
\]

Benchmark returns are percentage changes of \(B_t\). No transaction costs are deducted. This differs from the strategy, which rebalances to its target weights and can hold cash.

## 7. Temporal evaluation

Returns on or before 2021-12-31 are labeled in sample; later returns are labeled out of sample. Full-sample results are also reported.

No parameters were tuned for this demonstration. Consequently, the split illustrates evaluation mechanics rather than a complete research protocol. In a real study, all model and parameter choices must be fixed using training information only, and the holdout must not guide repeated revisions.

## 8. Performance measures

For a return series with \(n\) observations and annualization \(A=252\):

- **Total return:** \(\prod_t(1+R_t)-1\)
- **Annualized return:** \(\left[\prod_t(1+R_t)\right]^{A/n}-1\)
- **Annualized volatility:** sample standard deviation of returns multiplied by \(\sqrt{A}\)
- **Sharpe ratio:** mean daily return divided by sample daily standard deviation, multiplied by \(\sqrt{A}\), with a zero risk-free rate
- **Drawdown:** current wealth divided by its prior running peak minus one, with initial capital included as a possible peak

Annualization assumes a representative daily sampling process. Sharpe ratios can be misleading for non-normal, autocorrelated, or short return histories and should not be interpreted alone.
