"""Decision-time D72 D3 proof reconstruction for recovered Monster50 weak repeats."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")


def apply_d72_d3_guard(trades: pd.DataFrame, market_rows: pd.DataFrame) -> pd.DataFrame:
    """Release a repeated weak ignition at the next open after an unreclaimed D3."""
    output = trades.copy()
    for column in ("entry_date", "exit_date"):
        output[column] = pd.to_datetime(output[column], errors="raise")
    output["code"] = output.code.astype(str).str.zfill(4)
    market = market_rows.copy()
    market["date"] = pd.to_datetime(market.date, errors="raise")
    market["code"] = market.code.astype(str).str.zfill(4)
    market = market.dropna(subset=["open", "close"]).sort_values(["code", "date"])
    if market.date.max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 market input detected")
    by_code = {code: block.reset_index(drop=True) for code, block in market.groupby("code", sort=False)}
    output["d72_d3_exit_applied"] = False
    output["d72_d3_decision"] = "NOT_IN_RECOVERED_WEAK_REPEAT_SCOPE"
    eligible = output.run_one_state.eq("WEAK_IGNITION") & output.d72_weak_repeat_pressure.astype(bool)
    for index, trade in output.loc[eligible].iterrows():
        block = by_code.get(trade.code)
        if block is None:
            output.loc[index, "d72_d3_decision"] = "NO_OBSERVABLE_MARKET_WINDOW"
            continue
        window = block.loc[block.date.ge(trade.entry_date) & block.date.le(trade.exit_date)].head(4).reset_index(drop=True)
        if len(window) < 4:
            output.loc[index, "d72_d3_decision"] = "INSUFFICIENT_D3_NEXT_OPEN_WINDOW"
            continue
        entry = float(trade.entry_price)
        d1 = float(window.loc[0, "close"]) / entry - 1.0
        d3 = float(window.loc[2, "close"]) / entry - 1.0
        release_date = pd.Timestamp(window.loc[3, "date"])
        if d1 <= -0.03 and d3 <= -0.03 and release_date < trade.exit_date:
            release_price = float(window.loc[3, "open"])
            output.loc[index, ["exit_date", "exit_price", "holding_sessions", "realized_return", "exit_reason", "d72_d3_exit_applied", "d72_d3_decision"]] = [
                release_date.date().isoformat(),
                release_price,
                4,
                release_price / entry - 1.0,
                "D72_WEAK_REPEAT_D3_UNRECLAIMED_NEXT_OPEN",
                True,
                "D1_AND_D3_LE_MINUS_3PCT_RELEASE_NEXT_OPEN",
            ]
        else:
            output.loc[index, "d72_d3_decision"] = "D3_RECLAIM_OR_NO_EARLIER_RELEASE"
    return output


def _archive(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def run(trades_path: Path, source: Path, output_path: Path, summary_path: Path, years: tuple[int, ...]) -> dict[str, object]:
    trades = pd.read_csv(trades_path, low_memory=False)
    market = pd.concat([load_nested_yearly_market_csv(_archive(source, year), year) for year in years], ignore_index=True)
    output = apply_d72_d3_guard(trades, market)
    if pd.to_datetime(output[["entry_date", "exit_date"]].stack()).max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 output detected")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False, compression="gzip")
    summary = {
        "basis": "D72_C6_WEAK_ONLY_REPEAT_D3_GUARDED__CURRENT_CARRIER_DECISION_TIME_RECONSTRUCTION__NON_FORMAL__NOT_PIT_CERTIFICATION__NOT_PERFORMANCE",
        "uses_2026_outcomes": False,
        "market_years_loaded": list(years),
        "weak_repeat_scope": int((output.run_one_state.eq("WEAK_IGNITION") & output.d72_weak_repeat_pressure.astype(bool)).sum()),
        "d72_d3_exit_applied": int(output.d72_d3_exit_applied.sum()),
        "source_note": "D72 scope and D5-to-D3 rule from current Run One model authority; D3 unreclaimed threshold recovered from D65-G2 D3 reclaim guard evidence.",
    }
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--years", type=int, nargs="+", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.trades, args.source, args.output, args.summary, tuple(args.years)), indent=2))
