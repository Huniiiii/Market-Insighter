import numpy as np
import pandas as pd
import pytest

from src.indicators import correlation_matrix, latest_change_table, rolling_correlation, to_moves


def test_to_moves_respects_price_and_rate_units():
    index = pd.bdate_range("2026-01-01", periods=4)
    levels = pd.DataFrame(
        {"SPY": [100.0, 101.0, 102.01, 103.0301], "US10Y": [4.00, 4.05, 4.02, 4.12]},
        index=index,
    )
    moves = to_moves(levels)
    assert moves.loc[index[1], "SPY"] == pytest.approx(0.01)
    assert moves.loc[index[1], "US10Y"] == pytest.approx(5.0)


def test_latest_change_table_labels_basis_points():
    index = pd.bdate_range("2026-01-01", periods=25)
    levels = pd.DataFrame({"US10Y": np.linspace(4.0, 4.24, 25)}, index=index)
    table = latest_change_table(levels)
    assert table.loc["US10Y", "change_unit"] == "bps"
    assert table.loc["US10Y", "1W"] == pytest.approx(5.0)


def test_rolling_correlation_rejects_same_series():
    levels = pd.DataFrame({"SPY": range(10)}, index=pd.bdate_range("2026-01-01", periods=10))
    with pytest.raises(ValueError, match="different"):
        rolling_correlation(levels, "SPY", "SPY", 5)


def test_price_moves_keep_monday_return_when_macro_rows_include_weekend():
    levels = pd.DataFrame(
        {"SPY": [100.0, np.nan, np.nan, 110.0], "FEDFUNDS": [1.0] * 4},
        index=pd.date_range("2022-01-07", periods=4),
    )
    assert to_moves(levels).loc["2022-01-10", "SPY"] == pytest.approx(0.1)


def test_correlations_use_common_endpoints_and_ignore_unrelated_calendar_rows():
    index = pd.bdate_range("2022-01-03", periods=8)
    paired = pd.DataFrame(
        {"SPY": [100, 101, 99, 104, 102, 107, 105, 109],
         "US10Y": [1.0, 1.1, 0.9, 1.2, 1.15, 1.25, 1.1, 1.3]}, index=index,
    )
    paired.loc[index[3], "US10Y"] = np.nan
    mixed = paired.reindex(pd.date_range(index[0], index[-1]))
    mixed["FEDFUNDS"] = 0.2
    common = paired.dropna()
    expected = common.SPY.pct_change(fill_method=None).corr(common.US10Y.diff())
    assert correlation_matrix(mixed).loc["SPY", "US10Y"] == pytest.approx(expected)
    pd.testing.assert_series_equal(
        rolling_correlation(mixed, "SPY", "US10Y", 5),
        rolling_correlation(common, "SPY", "US10Y", 5),
    )


