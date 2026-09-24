"""Fixed-horizon high-ret20 winner extension, using no outcome labels."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")


def extend_high_priority_exits(
    rows: pd.DataFrame, market: pd.DataFrame, *, extension_sessions: int, minimum_percentile: float = .75
) -> pd.DataFrame:
    if extension_sessions < 1:
        raise ValueError("extension sessions must be positive")
    output = rows.copy()
    output["code"] = output.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    output["exit_date"] = pd.to_datetime(output.exit_date, errors="raise")
    output["yearly_reset_eligibility_exit_date"] = output.exit_date
    prices = market.copy()
    prices["date"] = pd.to_datetime(prices.date, errors="raise")
    prices["code"] = prices.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    prices = prices.sort_values(["code", "date"]).reset_index(drop=True)
    prices["session_index"] = prices.groupby("code").cumcount()
    high = output.loc[output.ret20_percentile.ge(minimum_percentile), ["code", "exit_date"]].copy()
    high["output_index"] = high.index
    high = high.merge(prices[["code", "date", "session_index"]], left_on=["code", "exit_date"], right_on=["code", "date"], how="left")
    high["target_session_index"] = high.session_index + extension_sessions
    high = high.merge(
        prices[["code", "session_index", "date", "close"]],
        left_on=["code", "target_session_index"], right_on=["code", "session_index"], how="left", suffixes=("_original", "_target")
    ).dropna(subset=["date_target", "close"])
    output.loc[high.output_index, "exit_date"] = high.date_target.to_numpy()
    output.loc[high.output_index, "exit_price"] = high.close.to_numpy(dtype=float)
    return output


def _market(source: Path) -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return pd.concat(frames, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--extension-sessions", type=int, required=True)
    parser.add_argument("--minimum-percentile", type=float, default=.75)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    trades = pd.read_csv(args.trades, compression="infer", low_memory=False)
    if pd.to_datetime(trades.signal_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("sealed 2026 input detected")
    result = extend_high_priority_exits(trades, _market(args.source), extension_sessions=args.extension_sessions, minimum_percentile=args.minimum_percentile)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")


if __name__ == "__main__":
    main()
