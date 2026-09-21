"""Evaluate a bounded Job3 execution candidate without changing frozen G.

The candidate preserves the published COMPOSITION_027 / LIGHT_SWITCH_015
state and cap series.  Cuts are applied immediately; only a cap increase may
be held below the published cap for a fixed number of observable sessions.
This is research-only and never changes Job2's lifecycle Freeze.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import (
    DEFAULT_SOURCE,
    INITIAL_CAPITAL,
    _archive_for_year,
    _assert_trade_timing,
    _execution_caps,
    _load_trades,
    replay_year,
    sha256,
)


def confirmed_reentry_caps(
    desired_caps: dict[pd.Timestamp, float],
    sessions: pd.DatetimeIndex,
    *,
    confirmation_sessions: int,
) -> dict[pd.Timestamp, float]:
    """Delay only re-risking; applied caps always remain at or below G caps."""
    if confirmation_sessions < 0:
        raise ValueError("confirmation_sessions must be non-negative")
    if not sessions.empty and confirmation_sessions == 0:
        return dict(desired_caps)
    applied: dict[pd.Timestamp, float] = {}
    current: float | None = None
    raise_streak = 0
    for date in sessions:
        desired = float(desired_caps[date])
        if current is None:
            current = desired
        elif desired < current:
            current = desired
            raise_streak = 0
        elif desired > current:
            raise_streak += 1
            if raise_streak > confirmation_sessions:
                current = desired
                raise_streak = 0
        else:
            raise_streak = 0
        applied[date] = current
    return applied


def run(
    *,
    trades_path: Path,
    g_ledger_path: Path,
    source: Path,
    output_dir: Path,
    confirmation_sessions: int,
) -> None:
    trades = _load_trades(trades_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    all_nav: list[pd.DataFrame] = []
    all_events: list[pd.DataFrame] = []
    all_reductions: list[pd.DataFrame] = []
    schedules: list[pd.DataFrame] = []
    annual: list[dict[str, float | int]] = []
    excluded_cross_year = int((trades.entry_date.dt.year.ne(trades.exit_date.dt.year)).sum())
    for year in range(2017, 2026):
        market = load_nested_yearly_market_csv(_archive_for_year(source, year), year)
        market["date"] = pd.to_datetime(market.date)
        sessions = pd.DatetimeIndex(sorted(market.date.unique()))
        desired_caps, direct_caps = _execution_caps(g_ledger_path, sessions)
        execution_caps = confirmed_reentry_caps(desired_caps, sessions, confirmation_sessions=confirmation_sessions)
        schedule = pd.DataFrame({"date": sessions, "published_g_cap": [desired_caps[d] for d in sessions], "applied_execution_cap": [execution_caps[d] for d in sessions]})
        schedule["delayed_reentry"] = schedule.applied_execution_cap < schedule.published_g_cap
        schedule["year"] = year
        schedules.append(schedule)
        year_trades = trades.loc[trades.entry_date.dt.year.eq(year) & trades.exit_date.dt.year.eq(year)].copy()
        _assert_trade_timing(year_trades, market, direct_caps)
        relevant_codes = set(year_trades.code)
        market = market.loc[market.code.astype(str).str.zfill(4).isin(relevant_codes)].copy() if relevant_codes else market.iloc[0:0].copy()
        if year_trades.empty:
            nav = pd.DataFrame({"date": sessions, "g_cap_for_open": [execution_caps[d] for d in sessions]})
            nav["opening_nav"] = INITIAL_CAPITAL; nav["cash_close"] = INITIAL_CAPITAL
            nav["gross_open"] = 0.0; nav["gross_close"] = 0.0; nav["nav_close"] = INITIAL_CAPITAL
            nav["funded_entry_count"] = 0; nav["entry_notional"] = 0.0; nav["cap_reduction_notional"] = 0.0; nav["untradable_gross_open"] = 0.0; nav["locked_lot_count_open"] = 0; nav["locked_exposure_open"] = 0.0; nav["locked_lot_count_close"] = 0; nav["locked_exposure_close"] = 0.0; nav["cap_shortfall"] = 0.0
            nav["open_cap_invariant"] = True; nav["drawdown"] = 0.0
            events = pd.DataFrame(); reductions = pd.DataFrame()
            stats = {"starting_capital": INITIAL_CAPITAL, "year_end_value": INITIAL_CAPITAL, "yearly_return": 0.0, "mdd": 0.0, "mean_gross_utilization": 0.0, "mean_idle_cash": 1.0, "funded_entry_lots": 0, "frozen_exit_lots": 0, "gap_price_adjusted_exit_lots": 0, "entry_notional": 0.0, "exit_notional": 0.0, "cap_reduction_notional": 0.0, "maximum_cap_shortfall": 0.0, "cap_shortfall_sessions": 0, "g0_locked_exposure_lots": 0, "forced_exit_lots": 0, "maximum_locked_exposure": 0.0, "locked_exposure_sessions": 0, "maximum_locked_duration_calendar_days": 0, "turnover_notional": 0.0, "sessions": int(len(nav)), "all_open_cap_invariants_pass": True}
        else:
            nav, events, reductions, stats = replay_year(year_trades, market, execution_caps, sessions, 1.0)
        nav["year"] = year
        if not events.empty:
            events["year"] = year
        if not reductions.empty:
            reductions["year"] = year
        all_nav.append(nav); all_events.append(events); all_reductions.append(reductions)
        annual.append({"year": year, **stats, "frozen_trade_identities_in_year": int(len(year_trades))})
    annual_frame = pd.DataFrame(annual)
    nav_frame = pd.concat(all_nav, ignore_index=True)
    events_frame = pd.concat([x for x in all_events if not x.empty], ignore_index=True) if any(not x.empty for x in all_events) else pd.DataFrame()
    reductions_frame = pd.concat([x for x in all_reductions if not x.empty], ignore_index=True) if any(not x.empty for x in all_reductions) else pd.DataFrame()
    schedule_frame = pd.concat(schedules, ignore_index=True)
    annual_frame.to_csv(output_dir / "yearly_reset_portfolio_profit_sum.csv", index=False)
    nav_frame.to_csv(output_dir / "daily_mark_to_market_nav.csv.gz", index=False, compression="gzip")
    events_frame.to_csv(output_dir / "executed_lot_events.csv.gz", index=False, compression="gzip")
    reductions_frame.to_csv(output_dir / "cap_reduction_events.csv.gz", index=False, compression="gzip")
    schedule_frame.to_csv(output_dir / "reentry_cap_schedule.csv", index=False)
    manifest = {
        "basis": "JOB3_BOUNDED_EXECUTION_REENTRY_CONFIRMATION__TRUE_STATEFUL_DAILY_MARK_TO_MARKET_YEARLY_RESET_PORTFOLIO_NAV__FRACTIONAL_ZERO_COST_RESEARCH_EXECUTION",
        "status": "CANDIDATE_EVALUATED_NOT_FREEZE",
        "uses_2026_outcomes": False,
        "frozen_baseline": "COMPOSITION_027__LIGHT_SWITCH_015__EQUAL_SCORE_BASELINE__UNCAPPED_EQUAL_M_BASELINE__OBSERVABLE_10D__FIRST_TRADABLE_OPEN_FORCED_EXIT",
        "candidate_id": f"REENTRY_CONFIRM_{confirmation_sessions}D",
        "mechanism": "Published G cap cuts immediate; only cap raises wait for confirmation sessions; applied cap never exceeds published G cap.",
        "confirmation_sessions": confirmation_sessions,
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "trade_input_sha256": sha256(trades_path),
        "g_ledger_sha256": sha256(g_ledger_path),
        "market_archive_sha256": {str(_archive_for_year(source, year).name): sha256(_archive_for_year(source, year)) for year in (2017, 2022)},
        "excluded_cross_year_frozen_identities": excluded_cross_year,
        "all_open_cap_invariants_pass": bool(annual_frame.all_open_cap_invariants_pass.all()),
        "maximum_cap_shortfall": float(annual_frame.maximum_cap_shortfall.max()),
        "cap_shortfall_sessions": int(annual_frame.cap_shortfall_sessions.sum()),
        "mean_year_end_value": float(annual_frame.year_end_value.mean()),
        "profit_sum_ntd": float((annual_frame.year_end_value - INITIAL_CAPITAL).sum()),
        "delayed_reentry_sessions": int(schedule_frame.delayed_reentry.sum()),
    }
    (output_dir / "portfolio_nav_result.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--g-ledger", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--confirmation-sessions", type=int, required=True)
    args = parser.parse_args()
    run(
        trades_path=args.trades,
        g_ledger_path=args.g_ledger,
        source=args.source,
        output_dir=args.output_dir,
        confirmation_sessions=args.confirmation_sessions,
    )
