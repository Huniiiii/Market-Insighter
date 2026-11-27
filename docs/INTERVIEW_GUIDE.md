# Market Insighter: interview walkthrough

[Live dashboard](https://huni-market-insighter.streamlit.app/) | [Project home](../README.md) | [Evidence downloads](../data/interview/README.md) | [Methodology](methodology.md)

**Author: Sanghun Kim.** This project demonstrates cross-asset research, portfolio construction and historical risk analysis. Its financial question is how changing equity/rate relationships and sector exposures affect portfolio risk across regimes.

## Claims and verification

| Resume claim | Result reproduced from the saved historical export | Where to verify |
|---|---|---|
| Nine macroeconomic and market series | Nine configured series: SPY, XLF, XLE, WTI, USD/CAD, USD/KRW, US10Y, FEDFUNDS, CPI | Sidebar Series selector; [configuration](../src/config.py) |
| SPY return / US10Y yield-change correlation reversal | 2016-2020: **0.407660**, rounds to **+0.41**; 2022-2024: **-0.126565**, rounds to **-0.13** | Cross-Asset heatmap; paired observation CSVs |
| 2022 stress comparison | Portfolio **-11.1%**, SPY **-23.8%**, difference **+12.7 percentage points** | Portfolio Risk; stress comparison CSV |
| COVID relative loss | Portfolio **-40.1%**, SPY **-33.4%**, difference **-6.7 percentage points** | Portfolio Risk; stress comparison CSV |
| VaR, Expected Shortfall and Euler decomposition | Historical return quantile, mean tail return and covariance-based volatility contributions | Portfolio Risk tables; [risk code](../src/risk.py); saved risk CSVs |

The frozen export was retrieved on **27 November 2026** and contains **seven selected series**, including the four needed for these claims. Nine describes the configured platform coverage, not the column count in this export. Each live provider can fail independently; inspect source warnings before interpreting results.

## 1. Verify the correlation regimes

1. Open the dashboard and expand the sidebar if needed.
2. Select **Live data**. Confirm the source label says **Live: FRED + Yahoo Finance**. Synthetic Demo data will produce different numbers.
3. In **Series**, keep at least **SPY** and **US10Y**. Other selected series should not change this pair's calculation.
4. Set **Start date = 2016-01-01** and **End date = 2020-12-31**. Press Enter or click outside each date field to apply it.
5. Open **Cross-Asset**. Set **First series = SPY**, **Second series = US10Y**. The rolling chart describes variation within the sample.
6. In the correlation heatmap, hover over the **SPY / US10Y** cell to inspect the **full-period Pearson correlation**, approximately **+0.41**. The last point on a 60-day rolling chart is a different statistic.
7. Change the dates to **2022-01-01 through 2024-12-31** and inspect the same heatmap cell. Expect approximately **-0.13**.
8. For exact offline reproduction, use [2016-2020 paired data](../data/interview/correlation_2016_2020.csv) and [2022-2024 paired data](../data/interview/correlation_2022_2024.csv). They contain 1,249 and 747 paired changes respectively.

SPY is transformed into simple adjusted-close returns; US10Y is transformed into yield changes in basis points. Both changes share common observed endpoints. The comparison shows a changing historical association; it does not establish that rates caused equity returns.

## 2. Verify the portfolio stress test

1. Stay in **Live data**. Set **Start date = 2015-12-31**, **End date = 2024-12-31**. Starting before the stress windows supplies the preceding price needed for the first return.
2. Keep **SPY**, **XLF** and **XLE** selected. If **WTI** is also selected, it must have **0** portfolio weight.
3. Open **Portfolio Risk**. Enter **SPY = 60**, **XLF = 20**, **XLE = 20**, and **WTI = 0** if shown. These inputs normalize to 60%, 20%, 20%.
4. Keep **Tail-risk confidence = 95%** to match the saved full-sample risk outputs.
5. Scroll to **Historical stress tests**. Inspect these inclusive windows:

| Window | Dates | Return observations | 60/20/20 portfolio | SPY only | Portfolio minus SPY |
|---|---|---:|---:|---:|---:|
| COVID selloff | 2020-02-19 to 2020-03-23 | 24 | -40.1% | -33.4% | -6.7 pp |
| 2022 rates shock | 2022-01-03 to 2022-10-14 | 198 | -11.1% | -23.8% | +12.7 pp |

6. Save a screenshot or table export of the 60/20/20 results.
   If the return columns are hidden, hover over the stress table and click **Fullscreen**, or use its bottom horizontal scrollbar. Capture the weights separately if the expanded table hides them.
7. Change weights to **SPY = 100**, **XLF = 0**, **XLE = 0**, **WTI = 0**. Save the SPY-only stress table as a separate comparison.
8. Restore **60 / 20 / 20 / 0**. Review VaR, Expected Shortfall and the component-risk table. Risk shares should sum to 100%, but need not equal capital weights.

Daily portfolio return is `0.60 x SPY return + 0.20 x XLF return + 0.20 x XLE return`. Stress return is `PRODUCT(1 + daily portfolio returns) - 1`. This is a daily-rebalanced portfolio with no transaction costs, not a buy-and-hold calculation or a weighted average of full-window cumulative returns.

The risk table reports VaR and Expected Shortfall as **signed returns**, typically negative. With 95% confidence, VaR is the fifth-percentile daily return and Expected Shortfall is the mean return at or below that cutoff. The saved risk metrics use the full 2015-12-31 to 2024-12-31 sample, not just one stress window.

### Interpreting the energy sleeve accurately

The 6.7 pp COVID underperformance includes the combined effect of sector allocation and daily rebalancing. Energy contributed, but attributing the entire gap only to energy is too strong. As a sensitivity check, replacing the 20% XLE sleeve with SPY creates an 80/20 SPY/XLF portfolio that returns **-35.3%** in the same window. The original portfolio is **4.8 pp** worse than that counterfactual. This is a replacement sensitivity, not a formal causal attribution.

Precise wording: **"The portfolio trailed SPY by 6.7 pp in the COVID selloff, with energy exposure contributing to underperformance."**

## 3. Download data and open it in Excel

### Export from the live app

1. Set the required source, dates and selected series before exporting.
2. Open **Data Explorer**.
3. Click **Download selected levels as CSV**. This exports the selected levels, rather than only the rows visible in the table.
4. Open your browser's Downloads folder and rename the file to include the period, for example `market_levels_2015_2024_live.csv`.
5. To export a displayed risk or stress table, hover over its upper-right corner and use the table's download icon when available. If that icon is not available in your browser, use the saved CSVs below.

### Use the fixed interview evidence

1. Open [Evidence downloads](../data/interview/README.md).
2. Click the required CSV, then **Download raw file** on GitHub. Download the two paired correlation files, `portfolio_daily_returns.csv` and `stress_comparison.csv`.
3. Alternatively, on the repository home click **Code > Download ZIP**, extract it, and open `data/interview`.
4. In Excel, start a blank workbook and select **Data > From Text/CSV**.
5. Select a CSV, confirm the **Comma** delimiter and correct numeric/date types, then click **Load**. For date-sensitive formulas, ensure the `date` column is a Date rather than text; use **Transform Data > Data Type > Date** if needed.
6. Repeat on separate worksheets for the other files.
7. Save as **Excel Workbook (.xlsx)**, for example `Market_Insighter_Interview_Verification.xlsx`.

CSV files contain values. Saving them as `.xlsx` does not create a formula-based risk model; the following checks add independent calculations.

### Recalculate a correlation in Excel

1. Open either paired correlation CSV. Its columns are `date`, `SPY`, `US10Y`, `SPY_return`, `US10Y_change_bps`.
2. In **F2**, type `Recomputed SPY return`; in **G2**, type `Recomputed yield change`.
3. In **F3**, enter `=B3/B2-1`. In **G3**, enter `=(C3-C2)*100`.
4. Fill both formulas to the last populated row: **1251** for 2016-2020, **749** for 2022-2024.
5. In an empty cell, enter `=CORREL(F3:F1251,G3:G1251)` for the first file, or `=CORREL(F3:F749,G3:G749)` for the second.
6. Format to two decimals: expect **0.41** and **-0.13**. The first observed level is a starting point and has no within-period return.

### Recalculate stress performance in Excel 365

1. Import `portfolio_daily_returns.csv` as an Excel table and name the table **Returns** under **Table Design > Table Name**.
2. Confirm its date column contains Excel dates. Its SPY, XLF and XLE columns are decimal returns, not prices.
3. In a new table column, enter `=0.6*[@SPY]+0.2*[@XLF]+0.2*[@XLE]`. It should match `portfolio_return`.
4. In an empty cell outside the table, enter:

```excel
=PRODUCT(FILTER(Returns[portfolio_growth_factor],(Returns[date]>=DATE(2022,1,3))*(Returns[date]<=DATE(2022,10,14))))-1
```

5. For SPY, use the same formula with `SPY_growth_factor` instead of `portfolio_growth_factor`.
6. Format both cells as percentages with one decimal: **-11.1%** and **-23.8%**. Subtract the SPY result from the portfolio result and multiply by 100 to get **12.7 percentage points**.
7. Repeat with dates **2020-02-19** and **2020-03-23** for **-40.1%**, **-33.4%**, and **-6.7 pp**.

## 4. Take screenshots, step by step (Windows)

1. Reproduce the settings above and wait for the app to finish updating.
2. Keep the app title, **Live data** source, dates and relevant assumptions visible. Reduce browser zoom to **80-90%** only if needed for a legible capture.
3. Press **Windows + Shift + S**, choose **Rectangle**, and drag around the relevant app area.
4. Click the Snipping Tool notification, press **Ctrl + S**, and save as PNG.
5. Capture the following files:

| Suggested filename | Required visible content |
|---|---|
| `market_correlation_2016_2020.png` | Live source, period, SPY/US10Y selection and heatmap value |
| `market_correlation_2022_2024.png` | Same evidence for the second regime |
| `market_portfolio_60_20_20.png` | Weights and COVID/2022 stress rows; take two captures if they do not fit |
| `market_spy_benchmark.png` | SPY 100% weights and matching stress rows |
| `market_risk_decomposition.png` | 60/20/20 weights, confidence and component-risk table |

6. To export a chart alone, hover over its upper-right toolbar and click the camera icon **Download plot as a PNG**. Save an accompanying screenshot with the settings because a chart-only PNG may omit them.
7. Keep each capture with the CSV from the same run. Record the retrieval date; do not substitute synthetic sample charts for historical results.

No app screenshots are asserted to exist in this evidence pack. The existing `charts/` images and `reports/sample_market_report.pdf` are synthetic demonstrations.

## 5. Optional offline verification

From a downloaded copy of this repository, with pandas and NumPy installed:

```bash
python scripts/verify_resume.py
python scripts/verify_resume.py --export-dir data/interview
```

The first command verifies the input file checksum and all rounded headline claims without API access. The second regenerates the CSV evidence. The regression tests also check common observation dates, weekend rows, zero portfolio weights and monthly CPI transformations.

Live vendor data may be revised. If live numbers differ, retain the source/date labels and compare the downloaded levels with the frozen snapshot. Do not silently replace a historical value or switch to Demo data. The frozen snapshot provides the reproducible reference for the claims above; its 2015-2024 history does not verify the GFC window. The bundled event calendar remains illustrative even when live market levels are selected.
