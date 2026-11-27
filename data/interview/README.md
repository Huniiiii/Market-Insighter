# Historical interview evidence

These files reproduce the resume's correlation and portfolio stress figures. They are separate from the synthetic files in `data/sample`, `charts` and the sample PDF report.

## Source and provenance

- Retrieved on **27 November 2026** from the [live dashboard](https://huni-market-insighter.streamlit.app/) using **Live data > Data Explorer > Download selected levels as CSV**.
- Requested period: **2015-12-31 through 2024-12-31**; 2,349 date rows in the original export.
- Original browser filename: `market_insighter_levels (3).csv`; the bytes are preserved as `market_levels_2015_2024.csv`.
- Selected series: SPY, XLF, XLE, WTI, USDCAD, USDKRW and US10Y. The platform additionally configures FEDFUNDS and CPI; those two are not in this snapshot and are not needed for these claims.
- SPY/XLF/XLE and the other market series come from Yahoo Finance through `yfinance`; the loader requests adjusted closes with `auto_adjust=True`. US10Y is the [FRED DGS10 series](https://fred.stlouisfed.org/series/DGS10), expressed in percent.
- The source label was **Live: FRED + Yahoo Finance**. No synthetic data were substituted into this snapshot. This export is a later reproduction of the historical analysis, not asserted to be the original resume-development file or a point-in-time vendor vintage.
- SHA-256 of the original CSV bytes: `2a82105e529876105802f449bd8348afe0bdea7cb19cb0f6b9b75cbd511513f9`.

## Downloads

Open a file and choose **Download raw file** on GitHub, or download the repository using **Code > Download ZIP**.

| File | Contents |
|---|---|
| [market_levels_2015_2024.csv](market_levels_2015_2024.csv) | Original seven-series historical level export, including missing observations |
| [correlations.csv](correlations.csv) | Full-period Pearson correlations and observation counts |
| [correlation_2016_2020.csv](correlation_2016_2020.csv) | Paired levels and transformed observations for the first regime |
| [correlation_2022_2024.csv](correlation_2022_2024.csv) | Same for the second regime |
| [portfolio_daily_returns.csv](portfolio_daily_returns.csv) | ETF returns, daily portfolio/benchmark returns and growth factors |
| [stress_comparison.csv](stress_comparison.csv) | COVID and 2022 comparisons plus an energy-replacement sensitivity |
| [risk_metrics.csv](risk_metrics.csv) | Full-sample return/risk metrics at 95% confidence; 2% annual risk-free assumption for Sharpe |
| [component_risk.csv](component_risk.csv) | Full-sample Euler volatility contributions for 60/20/20 weights |

Returns in CSVs are decimals; multiply by 100 for percentages. Columns ending in `_pp` are already percentage points. Yields in the levels file are percentages; yield changes in the paired files are basis points. The paired files retain the first level row with blank change fields as the starting observation.

The portfolio uses daily rebalancing, common observed ETF dates and no transaction costs. Stress return dates are inclusive; the first return uses the preceding available price. Correlation regimes are filtered before changes are computed. Vendor adjustment revisions and alternate endpoint conventions can change results.

Run `python scripts/verify_resume.py` from the repository root to verify the SHA-256 and claims offline. Run `python scripts/verify_resume.py --export-dir data/interview` to regenerate the derived CSVs. See the [interview guide](../../docs/INTERVIEW_GUIDE.md) for exact app controls, independent Excel formulas and screenshots.
