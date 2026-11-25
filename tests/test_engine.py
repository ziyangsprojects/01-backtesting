import unittest

import numpy as np
import pandas as pd

from backtesting.engine import run_backtest
from backtesting.strategy import sma_crossover_weights


class BacktestEngineTests(unittest.TestCase):
    def setUp(self):
        self.dates = pd.date_range("2024-01-01", periods=3, freq="D")

    def test_target_weights_are_applied_one_period_later(self):
        prices = pd.DataFrame({"A": [100.0, 100.0, 110.0]}, index=self.dates)
        weights = pd.DataFrame({"A": [0.0, 1.0, 0.0]}, index=self.dates)
        result = run_backtest(prices, weights, transaction_cost_bps=0.0)
        np.testing.assert_allclose(result.gross_returns.to_numpy(), [0.0, 0.1])

    def test_initial_entry_is_charged_transaction_costs(self):
        prices = pd.DataFrame({"A": [100.0, 100.0, 100.0]}, index=self.dates)
        weights = pd.DataFrame({"A": [1.0, 1.0, 1.0]}, index=self.dates)
        result = run_backtest(prices, weights, transaction_cost_bps=10.0)
        np.testing.assert_allclose(result.turnover.to_numpy(), [1.0, 0.0])
        np.testing.assert_allclose(result.net_returns.to_numpy(), [-0.001, 0.0])

    def test_weight_drift_contributes_to_next_turnover(self):
        prices = pd.DataFrame(
            {
                "A": [100.0, 110.0, 110.0],
                "B": [100.0, 100.0, 100.0],
            },
            index=self.dates,
        )
        weights = pd.DataFrame(0.5, index=self.dates, columns=["A", "B"])
        result = run_backtest(prices, weights, transaction_cost_bps=0.0)
        drifted_a = 0.5 * 1.1 / 1.05
        expected_turnover = 2.0 * abs(0.5 - drifted_a)
        self.assertAlmostEqual(result.turnover.iloc[1], expected_turnover)

    def test_cash_portfolio_has_zero_returns(self):
        prices = pd.DataFrame({"A": [100.0, 110.0, 105.0]}, index=self.dates)
        weights = pd.DataFrame({"A": [0.0, 0.0, 0.0]}, index=self.dates)
        result = run_backtest(prices, weights, transaction_cost_bps=10.0)
        np.testing.assert_allclose(result.net_returns.to_numpy(), [0.0, 0.0])
        np.testing.assert_allclose(result.turnover.to_numpy(), [0.0, 0.0])

    def test_leveraged_weights_are_rejected(self):
        prices = pd.DataFrame({"A": [100.0, 101.0, 102.0]}, index=self.dates)
        weights = pd.DataFrame({"A": [1.1, 1.1, 1.1]}, index=self.dates)
        with self.assertRaisesRegex(ValueError, "100% invested"):
            run_backtest(prices, weights)

    def test_sma_weights_are_long_only_and_fully_defined(self):
        prices = pd.DataFrame(
            {"A": np.linspace(100.0, 150.0, 30)},
            index=pd.date_range("2024-01-01", periods=30, freq="D"),
        )
        weights = sma_crossover_weights(prices, fast_window=3, slow_window=5)
        self.assertTrue((weights.to_numpy() >= 0).all())
        self.assertTrue((weights.iloc[:4].to_numpy() == 0).all())
        np.testing.assert_allclose(weights.sum(axis=1).to_numpy(), [0.0] * 4 + [1.0] * 26)


if __name__ == "__main__":
    unittest.main()
