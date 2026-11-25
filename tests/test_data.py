import unittest

import pandas as pd
from pandas.testing import assert_frame_equal

from backtesting.data import generate_synthetic_prices, validate_prices


class PriceValidationTests(unittest.TestCase):
    def setUp(self):
        self.dates = pd.date_range("2024-01-01", periods=3, freq="D")
        self.prices = pd.DataFrame({"A": [100.0, 101.0, 102.0]}, index=self.dates)

    def test_unsorted_prices_are_sorted(self):
        shuffled = self.prices.iloc[::-1]
        validated = validate_prices(shuffled)
        assert_frame_equal(validated, self.prices)

    def test_duplicate_dates_are_rejected(self):
        duplicated = pd.concat([self.prices, self.prices.iloc[[-1]]])
        with self.assertRaisesRegex(ValueError, "duplicate dates"):
            validate_prices(duplicated)

    def test_non_positive_prices_are_rejected(self):
        invalid = self.prices.copy()
        invalid.iloc[1, 0] = 0.0
        with self.assertRaisesRegex(ValueError, "strictly positive"):
            validate_prices(invalid)

    def test_missing_prices_are_rejected(self):
        invalid = self.prices.copy()
        invalid.iloc[1, 0] = float("nan")
        with self.assertRaisesRegex(ValueError, "missing or infinite"):
            validate_prices(invalid)

    def test_synthetic_data_are_reproducible(self):
        first = generate_synthetic_prices(seed=11, n_assets=3, n_periods=30)
        second = generate_synthetic_prices(seed=11, n_assets=3, n_periods=30)
        assert_frame_equal(first, second)


if __name__ == "__main__":
    unittest.main()
