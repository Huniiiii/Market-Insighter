"""Offline regression checks for the public interview evidence."""

import importlib.util
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from src.indicators import correlation_matrix, to_moves
from src.risk import component_risk_contribution, portfolio_returns


class InterviewEvidenceTests(unittest.TestCase):
    def test_frozen_historical_claims(self):
        path = Path(__file__).resolve().parents[1] / "scripts/verify_resume.py"
        spec = importlib.util.spec_from_file_location("verify_resume", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        outputs = module.calculate()
        self.assertEqual(len(outputs["correlations"]), 2)
        self.assertEqual(len(outputs["stress_comparison"]), 2)

    def test_weekends_and_zero_weights_do_not_erase_returns(self):
        dates = pd.to_datetime(["2024-01-05", "2024-01-06", "2024-01-08", "2024-01-09"])
        levels = pd.DataFrame({"SPY": [100, np.nan, 110, 99],
                               "XLF": [100, np.nan, 90, 99],
                               "XLE": [np.nan] * 4}, index=dates)
        result = portfolio_returns(levels, {"SPY": 60, "XLF": 40, "XLE": 0})
        np.testing.assert_allclose(result, [0.02, -0.02], atol=1e-12)
        self.assertAlmostEqual(component_risk_contribution(levels, {"SPY": 60, "XLF": 40})["Risk Share"].sum(), 1)
        self.assertAlmostEqual(to_moves(levels).loc[dates[2], "SPY"], 0.1)

    def test_pair_changes_share_observed_endpoints(self):
        dates = pd.date_range("2024-01-01", periods=6)
        levels = pd.DataFrame({"SPY": [100, 101, 105, 104, 108, 107],
                               "US10Y": [4.0, np.nan, 4.1, 4.2, 4.0, 4.3]}, index=dates)
        common = levels.dropna()
        expected = common.SPY.pct_change(fill_method=None).corr(common.US10Y.diff() * 100)
        self.assertAlmostEqual(correlation_matrix(levels).loc["SPY", "US10Y"], expected)

    def test_cpi_keeps_its_monthly_frequency(self):
        dates = pd.date_range("2022-01-01", "2024-12-31")
        months = pd.date_range("2022-01-01", "2024-12-01", freq="MS")
        cpi = pd.Series(100 + np.arange(len(months)) ** 1.2, index=months)
        prices = pd.Series(100 + np.sin(np.arange(len(dates))) + np.arange(len(dates)) / 20, index=dates)
        prices.loc[dates.dayofweek >= 5] = np.nan
        levels = pd.DataFrame({"SPY": prices, "CPI": cpi})
        expected = prices.dropna().pct_change(fill_method=None).corr(cpi.pct_change(12, fill_method=None) * 100)
        self.assertAlmostEqual(correlation_matrix(levels).loc["SPY", "CPI"], expected)


if __name__ == "__main__":
    unittest.main()
