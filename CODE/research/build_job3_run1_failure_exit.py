"""Build a current-baseline, outcome-safe Run One D62/D63 transfer challenger.

The historical D62/D63 accepted-path rules are not copied.  This builder uses
only an entry's decision-time I availability to choose the weak/unconfirmed
scope, then lets the existing next-open D62 reconstruction modify exits after
observable D1/D3 market states.  It never changes the frozen selector, entry,
G state, allocation, or sizing fields.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.rapid20.d62_proxy_failure_exit import apply_d62_failure_exit
from CODE.research.build_job3_i_revenue_inventory import attach_latest_revenue
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


def _archive(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def _market(source: Path, years: list[int], codes: set[str]) -> pd.DataFrame:
    frames = []
    for year in years:
        rows = load_nested_yearly_market_csv(_archive(source, year), year)
        rows["code"] = rows.code.astype(str).str.zfill(4)
        frames.append(rows.loc[rows.code.isin(codes)].copy())
    return pd.concat(frames, ignore_index=True)


def select_base_signal_year(base: pd.DataFrame, year: int) -> pd.DataFrame:
    """Bound a recovery chunk without changing its decision-time identity set."""
    result = base.copy()
    result["signal_date"] = pd.to_datetime(result.signal_date, errors="raise")
    return result.loc[result.signal_date.dt.year.eq(year)].copy()


def build(
    base: pd.DataFrame,
    panel: pd.DataFrame,
    market: pd.DataFrame,
    variant: str,
    target_years: set[int],
) -> tuple[pd.DataFrame, int]:
    """Apply the fixed next-open failure overlay to weak/unconfirmed rows only."""
    result = base.copy()
    for column in ("signal_date", "entry_date", "exit_date"):
        result[column] = pd.to_datetime(result[column], errors="raise")
    result["code"] = result.code.astype(str).str.zfill(4)
    if result.empty:
        return result, 0
    if result[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 base ledger detected")
    # YEARLY_RESET eligibility belongs to the frozen identity, not the
    # counterfactual exit.  Without this pin, an earlier exit can silently
    # admit a trade that the frozen annual carrier excluded for crossing year
    # end, which would turn an Exit test into an Entry-universe change.
    result["yearly_reset_eligibility_exit_date"] = result.exit_date

    # ``attach_latest_revenue`` groups by code and concatenates groups, so its
    # positional index is not a safe carrier identity.  Preserve the original
    # frozen row identity explicitly before entering that adapter.
    result["_source_row_id"] = result.index
    annotated = attach_latest_revenue(result, panel)
    i_confirmed = annotated.positive_yoy.fillna(False).astype(bool) & annotated.accelerating_yoy.fillna(False).astype(bool)
    weak_scope = (
        annotated.signal_date.dt.year.isin(target_years)
        & ~i_confirmed
        & ~annotated.tier.eq("HIGH_PRECISION")
    )
    candidate = annotated.loc[weak_scope].copy()
    if candidate.empty:
        return result, 0
    # The frozen carrier calls this field ``holding_sessions`` while the
    # recovered D62 adapter uses its historical ``holding_bd`` name.  Keep the
    # carrier schema stable and map only at the explicit adapter boundary.
    candidate["holding_bd"] = pd.to_numeric(candidate["holding_sessions"], errors="raise")
    candidate["_job3_row_id"] = candidate["_source_row_id"].astype(int)
    replay = apply_d62_failure_exit(candidate, market, variant)
    replay["_job3_row_id"] = replay._job3_row_id.astype(int)
    applied = replay.loc[replay.failure_exit_applied.astype(bool)].copy()
    for _, row in applied.iterrows():
        index = int(row["_job3_row_id"])
        result.loc[index, "exit_date"] = pd.Timestamp(row["exit_date"])
        result.loc[index, "exit_price"] = float(row["exit_price"])
        result.loc[index, "realized_return"] = float(row["realized_return"])
        result.loc[index, "exit_reason"] = str(row["exit_reason"])
        if "holding_sessions" in result:
            result.loc[index, "holding_sessions"] = int(row["holding_bd"])
    if (result.exit_date < result.entry_date).any():
        raise AssertionError("failure overlay created an exit before entry")
    return result.drop(columns=["_source_row_id"]), len(applied)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a weak/unconfirmed next-open D62 transfer candidate.")
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--market-source", type=Path, required=True)
    parser.add_argument("--variant", default="D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN")
    parser.add_argument("--years", nargs="+", type=int, required=True)
    parser.add_argument("--base-signal-year", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if any(year < 2017 or year > 2025 for year in args.years):
        raise ValueError("target years must be within sealed 2017-2025")
    base = pd.read_csv(args.base, low_memory=False)
    base["_job3_carrier_row"] = base.index
    if args.base_signal_year is not None:
        base = select_base_signal_year(base, args.base_signal_year)
    panel = pd.read_csv(args.panel, parse_dates=["available_at"], low_memory=False)
    codes = set(base.code.astype(str).str.zfill(4))
    market = _market(args.market_source, args.years, codes)
    output, applied = build(base, panel, market, args.variant, set(args.years))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output, index=False, compression="gzip")
    args.output.with_suffix(".manifest.json").write_text(
        json.dumps(
            {
                "basis": "JOB3_RUN1_TRANSFER_R3__WEAK_OR_I_UNCONFIRMED_NON_HP__NEXT_OPEN_D62_RECONSTRUCTION",
                "status": "COUNTERFACTUAL_INPUT_NOT_MODEL_PROMOTION",
                "variant": args.variant,
                "target_years": args.years,
                "failure_exits_applied": applied,
                "uses_2026_outcomes": False,
                "pit_status": "PIT_PROXY_RESEARCH_ONLY",
                "base_sha256": hashlib.sha256(args.base.read_bytes()).hexdigest(),
                "panel_sha256": hashlib.sha256(args.panel.read_bytes()).hexdigest(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
