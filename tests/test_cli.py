import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from backtesting.cli import run_from_config

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CommandLineIntegrationTests(unittest.TestCase):
    def test_demo_run_creates_complete_outputs(self):
        with tempfile.TemporaryDirectory(dir=PROJECT_ROOT) as temporary_directory:
            temporary_path = Path(temporary_directory)
            with (PROJECT_ROOT / "configs" / "demo.json").open(encoding="utf-8") as handle:
                config = json.load(handle)

            config["data"].update({"n_periods": 150, "n_assets": 3})
            config["strategy"].update({"fast_window": 5, "slow_window": 20})
            split_date = pd.bdate_range(start="2018-01-02", periods=150)[99]
            config["evaluation"]["in_sample_end"] = split_date.strftime("%Y-%m-%d")
            config["output_dir"] = str(temporary_path / "results")
            config_path = temporary_path / "config.json"
            with config_path.open("w", encoding="utf-8") as handle:
                json.dump(config, handle)

            output_dir = run_from_config(config_path)
            expected_files = {
                "daily_results.csv",
                "executed_weights.csv",
                "metrics.csv",
                "config_snapshot.json",
                "equity_curves.png",
                "drawdowns.png",
            }
            self.assertEqual({path.name for path in output_dir.iterdir()}, expected_files)
            for filename in expected_files:
                self.assertGreater((output_dir / filename).stat().st_size, 0)

            daily_results = pd.read_csv(output_dir / "daily_results.csv")
            self.assertEqual(len(daily_results), 149)


if __name__ == "__main__":
    unittest.main()
