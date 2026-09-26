"""Job4 corrected-target I×M, execution, and lifecycle research helpers.

All candidate rules use only decision-time or prior-close observable fields.
The module never changes G, the full-cohort target contract, or frozen upstream
Universe/Select/Entry semantics.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.build_job4_target_weight_evidence import (
    build_leader_audit,
    label_leaders,
)
from CODE.research.run_job2_block_g_portfolio_nav import (
    INITIAL_CAPITAL,
    _archive_for_year,
    _assert_trade_timing,
    _execution_caps,
    yearly_reset_trades_for_year,
)
from CODE.research.run_job4_target_weight_portfolio import (
    DEFAULT_SOURCE,
    replay_year_target_weight,
    validate_development_dates,
)


ALLOCATION_034_WEIGHTS = {
    "MONSTER50_RADAR": 0.4402614228844489,
    "MONSTER50_CORE": 1.2844166878772247,
    "RAPID20_RADAR": 1.125889572830708,
    "RAPID20_CORE": 1.0557994408916025,
    "RAPID20_HIGH_PRECISION": 1.093632875516016,
}

IM_FAMILIES = {
    "EQUAL_IM",
    "RET20_M",
    "ALLOCATION034_M",
    "REVENUE_I",
    "RET20_M_X_REVENUE_I",
    "RET20_M_X_ALLOCATION034_M",
    "RET20_M_X_ALLOCATION034_M_X_REVENUE_I",
}


def _normalized_code(values: pd.Series) -> pd.Series:
    return values.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)


def _validate_rows(rows: pd.DataFrame) -> pd.DataFrame:
    output = rows.copy()
    required = {"signal_date", "entry_date", "exit_date", "code"}
    if missing := required.difference(output.columns):
        raise ValueError(f"candidate rows missing {sorted(missing)}")
    for column in ("signal_date", "entry_date", "exit_date"):
        output[column] = pd.to_datetime(output[column], errors="raise")
        validate_development_dates(output[column])
    output["code"] = _normalized_code(output.code)
    return output


def build_im_scores(
    rows: pd.DataFrame,
    *,
    family: str,
    ret20_tilt: float = 1.0,
    revenue_confirmed: float = 1.4,
    revenue_unconfirmed: float = 0.5,
) -> pd.DataFrame:
    """Build one bounded I×M candidate while preserving semantic ownership."""
    if family not in IM_FAMILIES:
        raise ValueError(f"unsupported I×M family: {family}")
    if ret20_tilt not in {0.5, 1.0, 1.5}:
        raise ValueError("ret20 tilt must be one of 0.5, 1.0, 1.5")
    if revenue_confirmed <= 0 or revenue_unconfirmed <= 0:
        raise ValueError("revenue multipliers must be positive")
    output = _validate_rows(rows)
    if "current_cap" not in output:
        raise ValueError("candidate rows missing ['current_cap']")
    m_component = pd.Series(1.0, index=output.index)
    i_component = pd.Series(1.0, index=output.index)
    if "RET20_M" in family:
        if "ret20_percentile" not in output:
            raise ValueError("ret20 family requires ret20_percentile")
        percentile = pd.to_numeric(output.ret20_percentile, errors="raise")
        if (~percentile.between(0.0, 1.0)).any():
            raise ValueError("ret20 percentile must be in [0, 1]")
        m_component *= 1.0 + ret20_tilt * (percentile - 0.5)
    if "ALLOCATION034_M" in family:
        if "tier_identity" not in output:
            raise ValueError("Allocation-034 requires tier_identity")
        unknown = set(output.tier_identity.dropna().unique()).difference(ALLOCATION_034_WEIGHTS)
        if unknown or output.tier_identity.isna().any():
            raise ValueError(f"Allocation-034 unresolved tiers: {sorted(unknown)}")
        m_component *= output.tier_identity.map(ALLOCATION_034_WEIGHTS).astype(float)
    if "REVENUE_I" in family:
        required = {"i_revenue_available", "i_revenue_confirmed"}
        if missing := required.difference(output.columns):
            raise ValueError(f"revenue I requires {sorted(missing)}")
        available = output.i_revenue_available.fillna(False).astype(bool)
        confirmed = output.i_revenue_confirmed.fillna(False).astype(bool)
        i_component.loc[confirmed] = revenue_confirmed
        i_component.loc[available & ~confirmed] = revenue_unconfirmed
    output["information_i"] = i_component.astype(float)
    output["allocation_m"] = m_component.astype(float)
    output["m_score"] = output.information_i * output.allocation_m
    if (~np.isfinite(output.m_score) | output.m_score.le(0)).any():
        raise ValueError("I×M score must remain finite and positive")
    cap = pd.to_numeric(output.current_cap, errors="raise")
    if output.groupby("signal_date").current_cap.nunique().gt(1).any():
        raise ValueError("signal timestamp has multiple G caps")
    denominator = output.m_score.groupby(output.signal_date).transform("sum")
    output["allocation_fraction"] = cap * output.m_score / denominator
    output["sized_allocation_fraction"] = output.allocation_fraction
    output["allocation_candidate_id"] = family
    output["im_candidate_id"] = family
    return output


def restore_frozen_lifecycle(rows: pd.DataFrame) -> pd.DataFrame:
    """Restore the pre-extension eligibility exit carried by prior research."""
    output = rows.copy()
    if "yearly_reset_eligibility_exit_date" in output:
        frozen = pd.to_datetime(output.yearly_reset_eligibility_exit_date, errors="raise")
        validate_development_dates(frozen)
        output["exit_date"] = frozen
    return output


def _market_index(market: pd.DataFrame) -> dict[str, pd.DataFrame]:
    prices = market.copy()
    prices["date"] = pd.to_datetime(prices.date, errors="raise")
    validate_development_dates(prices.date)
    prices["code"] = _normalized_code(prices.code)
    return {
        code: group.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
        for code, group in prices.groupby("code", sort=False)
    }


def apply_fixed_winner_extension(
    rows: pd.DataFrame,
    market: pd.DataFrame,
    *,
    extension_sessions: int,
    minimum_percentile: float = 0.75,
) -> pd.DataFrame:
    """Extend signal-time high-conviction identities by a fixed session count."""
    if extension_sessions < 1:
        raise ValueError("extension sessions must be positive")
    output = _validate_rows(rows)
    if "ret20_percentile" not in output:
        raise ValueError("fixed extension requires ret20_percentile")
    output["yearly_reset_eligibility_exit_date"] = output.exit_date
    indexed = _market_index(market)
    for index, row in output.loc[output.ret20_percentile.ge(minimum_percentile)].iterrows():
        prices = indexed.get(row.code)
        if prices is None:
            continue
        dates = pd.DatetimeIndex(prices.date)
        position = int(dates.searchsorted(row.exit_date, side="left"))
        if position >= len(dates):
            continue
        same_year = np.flatnonzero(dates.year == row.exit_date.year)
        if not len(same_year):
            continue
        target = min(position + extension_sessions, int(same_year[-1]))
        output.at[index, "exit_date"] = dates[target]
    return output


def extend_winner_lifecycle_dynamic(
    rows: pd.DataFrame,
    market: pd.DataFrame,
    *,
    max_extension_sessions: int = 20,
    minimum_percentile: float = 0.75,
    minimum_ret10: float = 0.0,
    minimum_ret20: float = 0.0,
) -> pd.DataFrame:
    """Extend while the prior close retains positive observable trend.

    The decision for open session k uses returns ending at close k-1.  Future
    prices after the chosen exit therefore cannot affect that exit decision.
    """
    if max_extension_sessions < 1:
        raise ValueError("maximum extension must be positive")
    output = _validate_rows(rows)
    if "ret20_percentile" not in output:
        raise ValueError("dynamic extension requires ret20_percentile")
    output["yearly_reset_eligibility_exit_date"] = output.exit_date
    indexed = _market_index(market)
    for index, row in output.loc[output.ret20_percentile.ge(minimum_percentile)].iterrows():
        prices = indexed.get(row.code)
        if prices is None:
            continue
        dates = pd.DatetimeIndex(prices.date)
        close = pd.to_numeric(prices.close, errors="coerce")
        ret10 = close.pct_change(10)
        ret20 = close.pct_change(20)
        original = int(dates.searchsorted(row.exit_date, side="left"))
        if original >= len(dates):
            continue
        chosen = original
        final_same_year = int(np.flatnonzero(dates.year == row.exit_date.year)[-1])
        maximum = min(original + max_extension_sessions, final_same_year)
        while chosen < maximum:
            decision_index = chosen - 1
            if decision_index < 20:
                break
            if not (
                np.isfinite(ret10.iloc[decision_index])
                and np.isfinite(ret20.iloc[decision_index])
                and ret10.iloc[decision_index] > minimum_ret10
                and ret20.iloc[decision_index] > minimum_ret20
            ):
                break
            chosen += 1
        output.at[index, "exit_date"] = dates[chosen]
    return output


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def load_market(source: Path, years: tuple[int, ...] = tuple(range(2017, 2026))) -> pd.DataFrame:
    return pd.concat(
        [load_nested_yearly_market_csv(_archive_for_year(source, year), year) for year in years],
        ignore_index=True,
    )


def run_policy(
    rows: pd.DataFrame,
    *,
    candidate_id: str,
    g_ledger_path: Path,
    source: Path,
    output_dir: Path,
    no_trade_band_bps: float = 0.0,
    action_budget_per_side: int | None = None,
    priority_mode: str = "EXACT",
    transaction_cost_bps: float = 0.0,
    write_detail: bool = False,
) -> pd.DataFrame:
    """Run one fixed research policy over independent 2017-2025 years."""
    trades = _validate_rows(rows)
    output_dir.mkdir(parents=True, exist_ok=True)
    annual: list[dict[str, object]] = []
    nav_frames: list[pd.DataFrame] = []
    event_frames: list[pd.DataFrame] = []
    exposure_frames: list[pd.DataFrame] = []
    for year in range(2017, 2026):
        market = load_nested_yearly_market_csv(_archive_for_year(source, year), year)
        market["date"] = pd.to_datetime(market.date, errors="raise")
        sessions = pd.DatetimeIndex(sorted(market.date.unique()))
        execution_caps, direct_caps = _execution_caps(g_ledger_path, sessions)
        year_trades = yearly_reset_trades_for_year(trades, year)
        _assert_trade_timing(year_trades, market, direct_caps)
        relevant = set(year_trades.code)
        year_market = market.loc[_normalized_code(market.code).isin(relevant)].copy()
        nav, events, exposure, stats = replay_year_target_weight(
            year_trades,
            year_market,
            execution_caps,
            sessions,
            no_trade_band_bps=no_trade_band_bps,
            action_budget_per_side=action_budget_per_side,
            priority_mode=priority_mode,
            transaction_cost_bps=transaction_cost_bps,
        )
        nav["year"] = year
        events["year"] = year
        exposure["year"] = year
        nav_frames.append(nav)
        if not events.empty:
            event_frames.append(events)
        if not exposure.empty:
            exposure_frames.append(exposure)
        annual.append({"candidate_id": candidate_id, "year": year, **stats})
    result = pd.DataFrame(annual)
    all_nav = pd.concat(nav_frames, ignore_index=True)
    all_events = pd.concat(event_frames, ignore_index=True) if event_frames else pd.DataFrame()
    all_exposure = (
        pd.concat(exposure_frames, ignore_index=True) if exposure_frames else pd.DataFrame()
    )
    if not all_exposure.empty:
        daily_concentration = all_exposure.groupby(["year", "date"]).portfolio_weight.agg(
            hhi=lambda values: float(np.square(values).sum()),
            peak_code_weight="max",
        )
        annual_concentration = daily_concentration.groupby("year").agg(
            mean_hhi=("hhi", "mean"),
            peak_hhi=("hhi", "max"),
            peak_code_weight=("peak_code_weight", "max"),
        )
        result = result.merge(annual_concentration, on="year", how="left")
    if not all_events.empty and not all_exposure.empty:
        leader_summary, leader_daily, leader_episodes, leader_exits = build_leader_audit(
            label_leaders(trades), all_events, all_exposure, all_nav, source
        )
        leader_summary.insert(0, "candidate_id", candidate_id)
        leader_summary.to_csv(output_dir / "leader_code_exposure_summary.csv", index=False)
        if write_detail:
            leader_daily.to_csv(output_dir / "leader_daily_exposure.csv", index=False)
            leader_episodes.to_csv(output_dir / "leader_code_episode_audit.csv", index=False)
            leader_exits.to_csv(output_dir / "leader_exit_reason_counts.csv", index=False)
    result.to_csv(output_dir / "yearly_reset_portfolio_profit_sum.csv", index=False)
    if write_detail:
        all_nav.to_csv(
            output_dir / "daily_mark_to_market_nav.csv.gz", index=False, compression="gzip"
        )
        all_events.to_csv(
            output_dir / "target_weight_events.csv.gz", index=False, compression="gzip"
        )
        all_exposure.to_csv(
            output_dir / "daily_code_exposure.csv.gz", index=False, compression="gzip"
        )
    manifest = {
        "candidate_id": candidate_id,
        "status": "RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "basis": "CORRECTED_FULL_COHORT_TARGET_WEIGHT_YEARLY_RESET",
        "no_trade_band_bps": no_trade_band_bps,
        "action_budget_per_side": action_budget_per_side,
        "priority_mode": priority_mode,
        "transaction_cost_bps": transaction_cost_bps,
        "all_cap_invariants_pass": bool(result.all_open_cap_invariants_pass.all()),
        "maximum_cap_shortfall": float(result.maximum_cap_shortfall.max()),
        "profit_sum_ntd": float((result.year_end_value - INITIAL_CAPITAL).sum()),
    }
    (output_dir / "portfolio_nav_result.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--family", choices=sorted(IM_FAMILIES), required=True)
    parser.add_argument("--g-ledger", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--ret20-tilt", type=float, default=1.0)
    parser.add_argument("--revenue-confirmed", type=float, default=1.4)
    parser.add_argument("--revenue-unconfirmed", type=float, default=0.5)
    parser.add_argument("--candidate-id")
    parser.add_argument("--no-trade-band-bps", type=float, default=0.0)
    parser.add_argument("--action-budget-per-side", type=int)
    parser.add_argument(
        "--priority-mode",
        choices=["EXACT", "LARGEST_ERROR", "CONVICTION", "PROFIT_HARVEST", "DETERIORATION_X_PROFIT", "EVENT"],
        default="EXACT",
    )
    parser.add_argument("--transaction-cost-bps", type=float, default=0.0)
    parser.add_argument("--lifecycle", choices=["FROZEN", "FIXED", "DYNAMIC"], default="FROZEN")
    parser.add_argument("--extension-sessions", type=int, default=10)
    parser.add_argument("--write-detail", action="store_true")
    parser.add_argument("--preserve-carried-lifecycle", action="store_true")
    parser.add_argument("--candidate-trades-output", type=Path)
    args = parser.parse_args()
    rows = pd.read_csv(args.trades, dtype={"code": str}, low_memory=False)
    if not args.preserve_carried_lifecycle:
        rows = restore_frozen_lifecycle(rows)
    candidate = build_im_scores(
        rows,
        family=args.family,
        ret20_tilt=args.ret20_tilt,
        revenue_confirmed=args.revenue_confirmed,
        revenue_unconfirmed=args.revenue_unconfirmed,
    )
    if args.lifecycle != "FROZEN":
        market = load_market(args.source)
        if args.lifecycle == "FIXED":
            candidate = apply_fixed_winner_extension(
                candidate, market, extension_sessions=args.extension_sessions
            )
        else:
            candidate = extend_winner_lifecycle_dynamic(
                candidate, market, max_extension_sessions=args.extension_sessions
            )
    if args.candidate_trades_output:
        args.candidate_trades_output.parent.mkdir(parents=True, exist_ok=True)
        candidate.to_csv(args.candidate_trades_output, index=False, compression="gzip")
    run_policy(
        candidate,
        candidate_id=args.candidate_id or args.family,
        g_ledger_path=args.g_ledger,
        source=args.source,
        output_dir=args.output_dir,
        no_trade_band_bps=args.no_trade_band_bps,
        action_budget_per_side=args.action_budget_per_side,
        priority_mode=args.priority_mode,
        transaction_cost_bps=args.transaction_cost_bps,
        write_detail=args.write_detail,
    )


if __name__ == "__main__":
    main()
