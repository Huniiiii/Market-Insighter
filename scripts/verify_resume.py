"""Reproduce the interview figures from a checksummed historical CSV, offline."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import SERIES
from src.indicators import correlation_matrix, to_moves
from src.risk import component_risk_contribution, portfolio_returns, risk_metrics

SNAPSHOT = ROOT / "data/interview/market_levels_2015_2024.csv"
SHA256 = "2a82105e529876105802f449bd8348afe0bdea7cb19cb0f6b9b75cbd511513f9"


def calculate() -> dict[str, pd.DataFrame]:
    if hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Snapshot checksum changed; review provenance before verifying.")
    levels = pd.read_csv(SNAPSHOT, index_col="date", parse_dates=True).sort_index()
    outputs = {}
    rows = []
    for name, start, end, expected in [
        ("2016-2020", "2016-01-01", "2020-12-31", 0.41),
        ("2022-2024", "2022-01-01", "2024-12-31", -0.13),
    ]:
        paired = levels.loc[start:end, ["SPY", "US10Y"]].dropna()
        moves = to_moves(paired).dropna()
        value = correlation_matrix(paired).loc["SPY", "US10Y"]
        if round(value, 2) != expected:
            raise AssertionError(f"Correlation claim changed for {name}: {value}")
        rows.append({"period": name, "observations": len(moves),
                     "pearson_correlation": value, "resume_rounded": expected})
        evidence = paired.copy()
        evidence["SPY_return"] = moves["SPY"]
        evidence["US10Y_change_bps"] = moves["US10Y"]
        outputs["correlation_" + name.replace("-", "_")] = evidence
    outputs["correlations"] = pd.DataFrame(rows).set_index("period")

    prices = levels[["SPY", "XLF", "XLE"]].dropna()
    daily = prices.pct_change(fill_method=None).dropna()
    portfolio = portfolio_returns(levels, {"SPY": 60, "XLF": 20, "XLE": 20})
    benchmark = portfolio_returns(levels, {"SPY": 100}).reindex(portfolio.index)
    replacement = portfolio_returns(levels, {"SPY": 80, "XLF": 20})
    rows = []
    for name, start, end in [
        ("COVID selloff", "2020-02-19", "2020-03-23"),
        ("2022 rates shock", "2022-01-03", "2022-10-14"),
    ]:
        sample = portfolio.loc[start:end]
        spy = benchmark.reindex(sample.index)
        p_return = float((1 + sample).prod() - 1)
        spy_return = float((1 + spy).prod() - 1)
        replacement_return = float((1 + replacement.reindex(sample.index)).prod() - 1)
        rows.append({"scenario": name, "start": start, "end": end,
                     "observations": len(sample), "portfolio_return": p_return,
                     "SPY_return": spy_return, "difference_pp": (p_return - spy_return) * 100,
                     "return_with_XLE_replaced_by_SPY": replacement_return,
                     "energy_replacement_difference_pp": (p_return - replacement_return) * 100})
    stress = pd.DataFrame(rows).set_index("scenario")
    rates = stress.loc["2022 rates shock"]
    if (round(rates["portfolio_return"] * 100, 1), round(rates["SPY_return"] * 100, 1),
            round(rates["difference_pp"], 1)) != (-11.1, -23.8, 12.7):
        raise AssertionError("2022 stress figures do not match the resume.")
    if round(stress.loc["COVID selloff", "difference_pp"], 1) != -6.7:
        raise AssertionError("COVID relative-return figure does not match the resume.")
    outputs["stress_comparison"] = stress
    daily["portfolio_return"] = portfolio
    daily["SPY_benchmark_return"] = benchmark
    daily["portfolio_growth_factor"] = 1 + portfolio
    daily["SPY_growth_factor"] = 1 + benchmark
    outputs["portfolio_daily_returns"] = daily
    outputs["risk_metrics"] = pd.Series(risk_metrics(portfolio, benchmark), name="value").to_frame()
    contribution = component_risk_contribution(levels, {"SPY": 60, "XLF": 20, "XLE": 20})
    if not np.isclose(contribution["Risk Share"].sum(), 1):
        raise AssertionError("Euler risk shares do not sum to one.")
    outputs["component_risk"] = contribution
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-dir", type=Path, help="Write detailed CSV evidence to this directory")
    args = parser.parse_args()
    outputs = calculate()
    print(f"Configured series: {len(SERIES)}; historical snapshot: {SNAPSHOT.name}")
    print(f"SHA-256: {SHA256}")
    print(outputs["correlations"].to_string())
    print(outputs["stress_comparison"].to_string())
    print("PASS: all headline figures reproduce at the stated rounding.")
    if args.export_dir:
        args.export_dir.mkdir(parents=True, exist_ok=True)
        for name, frame in outputs.items():
            frame.to_csv(args.export_dir / f"{name}.csv")


if __name__ == "__main__":
    main()
