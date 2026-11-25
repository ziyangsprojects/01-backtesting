import math
import unittest

import pandas as pd

from backtesting.metrics import drawdown_series, performance_summary


class PerformanceMetricTests(unittest.TestCase):
    def test_compounded_total_return(self):
        returns = pd.Series([0.10, -0.05])
        summary = performance_summary(returns, annualization=252)
        self.assertAlmostEqual(summary["total_return"], 0.045)

    def test_initial_loss_counts_as_drawdown(self):
        returns = pd.Series([-0.10, 0.05])
        drawdowns = drawdown_series(returns)
        self.assertAlmostEqual(drawdowns.iloc[0], -0.10)
        self.assertAlmostEqual(drawdowns.min(), -0.10)

    def test_zero_volatility_produces_undefined_sharpe(self):
        returns = pd.Series([0.01, 0.01, 0.01])
        summary = performance_summary(returns)
        self.assertTrue(math.isnan(summary["sharpe_ratio"]))

    def test_empty_series_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            performance_summary(pd.Series(dtype=float))


if __name__ == "__main__":
    unittest.main()
