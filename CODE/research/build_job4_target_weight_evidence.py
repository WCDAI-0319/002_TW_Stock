"""Build compact comparison and leader evidence for Job4 target-weight repair."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import _archive_for_year
from CODE.research.run_job4_target_weight_portfolio import DEFAULT_SOURCE, validate_development_dates


TARGET_YEARS = (2019, 2024, 2025)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_code(values: pd.Series) -> pd.Series:
    return values.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)


def label_leaders(trades: pd.DataFrame) -> pd.DataFrame:
    """Attach the frozen hindsight audit labels used by prior Job3 work."""
    rows = trades.copy()
    rows["signal_date"] = pd.to_datetime(rows.signal_date, errors="raise")
    rows["entry_date"] = pd.to_datetime(rows.entry_date, errors="raise")
    rows["exit_date"] = pd.to_datetime(rows.exit_date, errors="raise")
    validate_development_dates(rows.signal_date)
    validate_development_dates(rows.entry_date)
    validate_development_dates(rows.exit_date)
    rows["code"] = normalize_code(rows.code)
    rows["year"] = rows.signal_date.dt.year
    ranks = rows.groupby("year").realized_return.rank(method="first", pct=True)
    rows["leader_decile"] = ranks.gt(0.9)
    rows["leader_quartile"] = ranks.gt(0.75)
    return rows


def build_yearly_comparison(
    corrected: pd.DataFrame, old: pd.DataFrame, benchmark: pd.DataFrame
) -> pd.DataFrame:
    old_columns = {
        "yearly_return": "old_return",
        "mdd": "old_mdd",
        "mean_gross_utilization": "old_utilization",
        "mean_idle_cash": "old_idle_cash",
        "turnover_notional": "old_turnover_notional",
    }
    corrected_columns = {
        "yearly_return": "corrected_return",
        "mdd": "corrected_mdd",
        "mean_gross_utilization": "corrected_utilization",
        "mean_idle_cash": "corrected_idle_cash",
        "mean_g_cap_utilization": "corrected_g_cap_utilization",
        "turnover_notional": "corrected_turnover_notional",
        "action_count": "corrected_action_count",
        "target_increases": "target_increases",
        "target_decreases": "target_decreases",
        "new_code_funded_at_prior_g_cap": "new_code_funded_at_prior_g_cap",
        "capital_redistributed_to_new_codes": "capital_redistributed_to_new_codes",
        "maximum_cap_shortfall": "maximum_cap_shortfall",
        "maximum_locked_exposure": "maximum_locked_exposure",
        "maximum_locked_cap_excess": "maximum_locked_cap_excess",
        "locked_exposure_sessions": "locked_exposure_sessions",
        "all_open_cap_invariants_pass": "all_open_cap_invariants_pass",
    }
    result = corrected[["year", *corrected_columns]].rename(columns=corrected_columns)
    result = result.merge(old[["year", *old_columns]].rename(columns=old_columns), on="year")
    result = result.merge(
        benchmark[["year", "total_return", "mdd"]].rename(
            columns={"total_return": "benchmark_0050_return", "mdd": "benchmark_0050_mdd"}
        ),
        on="year",
    )
    result["effect_vs_old"] = result.corrected_return - result.old_return
    result["corrected_excess_vs_0050"] = result.corrected_return - result.benchmark_0050_return
    result["old_excess_vs_0050"] = result.old_return - result.benchmark_0050_return
    return result


def _active_code_days(rows: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for item in rows[["code", "entry_date", "exit_date"]].itertuples(index=False):
        days = sessions[(sessions >= item.entry_date) & (sessions < item.exit_date)]
        if len(days):
            frames.append(pd.DataFrame({"date": days, "code": item.code}))
    if not frames:
        return pd.DataFrame(columns=["date", "code"])
    return pd.concat(frames, ignore_index=True).drop_duplicates()


def _post_exit_diagnostic(rows: pd.DataFrame, market: pd.DataFrame) -> dict[str, float | int]:
    prices = market.copy()
    prices["date"] = pd.to_datetime(prices.date, errors="raise")
    prices["code"] = normalize_code(prices.code)
    close = prices.pivot_table(index="date", columns="code", values="close", aggfunc="last")
    sessions = close.index.sort_values()
    returns_10: list[float] = []
    returns_20: list[float] = []
    for item in rows[["code", "exit_date", "exit_price"]].itertuples(index=False):
        location = sessions.searchsorted(item.exit_date, side="left")
        for horizon, target in ((10, returns_10), (20, returns_20)):
            future = location + horizon
            if future < len(sessions) and item.code in close.columns:
                value = close.at[sessions[future], item.code]
                if np.isfinite(value) and item.exit_price > 0:
                    target.append(float(value / item.exit_price - 1.0))
    return {
        "post_exit_10_session_observations": len(returns_10),
        "post_exit_10_session_mean_return": float(np.mean(returns_10)) if returns_10 else np.nan,
        "post_exit_10_session_positive_rate": float(np.mean(np.asarray(returns_10) > 0)) if returns_10 else np.nan,
        "post_exit_20_session_observations": len(returns_20),
        "post_exit_20_session_mean_return": float(np.mean(returns_20)) if returns_20 else np.nan,
        "post_exit_20_session_positive_rate": float(np.mean(np.asarray(returns_20) > 0)) if returns_20 else np.nan,
    }


def build_leader_audit(
    trades: pd.DataFrame,
    events: pd.DataFrame,
    exposure: pd.DataFrame,
    nav: pd.DataFrame,
    source: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    events = events.copy()
    exposure = exposure.copy()
    nav = nav.copy()
    events["date"] = pd.to_datetime(events.date, errors="raise")
    exposure["date"] = pd.to_datetime(exposure.date, errors="raise")
    nav["date"] = pd.to_datetime(nav.date, errors="raise")
    events["code"] = normalize_code(events.code)
    exposure["code"] = normalize_code(exposure.code)
    summaries: list[dict[str, object]] = []
    daily_frames: list[pd.DataFrame] = []
    episode_frames: list[pd.DataFrame] = []
    exit_frames: list[pd.DataFrame] = []
    for year in TARGET_YEARS:
        year_rows = trades.loc[trades.year.eq(year)].copy()
        leaders = year_rows.loc[year_rows.leader_decile].copy()
        leader_codes = set(leaders.code)
        year_exposure = exposure.loc[exposure.year.eq(year)].copy()
        year_events = events.loc[events.year.eq(year)].copy()
        year_nav = nav.loc[nav.year.eq(year)].copy()
        sessions = pd.DatetimeIndex(sorted(year_nav.date.unique()))
        active_days = _active_code_days(leaders, sessions)
        active_index = pd.MultiIndex.from_frame(active_days[["date", "code"]])
        exposure_index = pd.MultiIndex.from_frame(year_exposure[["date", "code"]])
        # A code is leader exposure only while at least one hindsight-labelled
        # leader identity is lifecycle-valid.  This avoids attributing exposure
        # held before the leader signal to the later leader episode.
        year_exposure["leader"] = exposure_index.isin(active_index)
        daily = year_exposure.groupby(["date", "leader"], as_index=False).agg(
            notional=("notional", "sum"), portfolio_weight=("portfolio_weight", "sum")
        )
        notionals = daily.pivot(index="date", columns="leader", values="notional").fillna(0.0)
        weights = daily.pivot(index="date", columns="leader", values="portfolio_weight").fillna(0.0)
        daily_out = pd.DataFrame({"date": year_nav.date}).drop_duplicates().set_index("date")
        daily_out["leader_notional"] = notionals.get(True, pd.Series(dtype=float)).reindex(daily_out.index).fillna(0.0)
        daily_out["nonleader_notional"] = notionals.get(False, pd.Series(dtype=float)).reindex(daily_out.index).fillna(0.0)
        daily_out["leader_portfolio_weight"] = weights.get(True, pd.Series(dtype=float)).reindex(daily_out.index).fillna(0.0)
        gross = daily_out.leader_notional + daily_out.nonleader_notional
        daily_out["leader_exposure_share"] = daily_out.leader_notional / gross.where(gross.gt(0), np.nan)
        daily_out["year"] = year
        daily_frames.append(daily_out.reset_index())

        exposed_pairs = year_exposure.loc[
            year_exposure.leader & year_exposure.notional.gt(0), ["date", "code"]
        ].drop_duplicates()
        first_exposure = exposed_pairs.groupby("code").date.min()
        episode = leaders.groupby("code", as_index=False).agg(
            leader_identity_count=("code", "size"),
            first_signal_date=("signal_date", "min"),
            first_approved_entry_date=("entry_date", "min"),
            last_exit_date=("exit_date", "max"),
            mean_realized_return=("realized_return", "mean"),
            peak_mfe=("MFE", "max"),
        )
        episode["first_held_date"] = episode.code.map(first_exposure)
        episode["ever_held"] = episode.first_held_date.notna()
        session_locations = {date: index for index, date in enumerate(sessions)}
        episode["entry_session_lag"] = [
            session_locations.get(held, np.nan) - session_locations.get(entry, np.nan)
            if pd.notna(held) else np.nan
            for held, entry in zip(episode.first_held_date, episode.first_approved_entry_date)
        ]
        held_counts = exposed_pairs.groupby("code").size()
        active_counts = active_days.groupby("code").size()
        episode["held_sessions"] = episode.code.map(held_counts).fillna(0).astype(int)
        episode["valid_sessions"] = episode.code.map(active_counts).fillna(0).astype(int)
        episode["hold_coverage"] = episode.held_sessions / episode.valid_sessions.where(episode.valid_sessions.gt(0), np.nan)
        code_exposure = year_exposure.loc[year_exposure.code.isin(leader_codes)].groupby("code").agg(
            average_portfolio_weight=("portfolio_weight", "mean"),
            peak_portfolio_weight=("portfolio_weight", "max"),
            capital_days=("notional", "sum"),
        )
        episode = episode.merge(code_exposure, on="code", how="left")
        episode["year"] = year
        episode_frames.append(episode)

        event_index = pd.MultiIndex.from_frame(year_events[["date", "code"]])
        at_cap = year_events.loc[
            year_events.event_type.eq("TARGET_INCREASE")
            & year_events.newly_valid.astype(bool)
            & year_events.prior_at_g_cap.astype(bool)
            & event_index.isin(active_index)
        ]
        date_leader_adds = at_cap.groupby("date").notional.sum()
        date_reductions = year_events.loc[year_events.event_type.eq("TARGET_DECREASE")].groupby("date").notional.sum()
        reallocated = pd.concat(
            [date_leader_adds.rename("add"), date_reductions.rename("reduce")], axis=1, sort=True
        ).fillna(0.0).min(axis=1).sum()

        exit_reasons = leaders.groupby("exit_reason", as_index=False).size().rename(columns={"size": "leader_identities"})
        exit_reasons["year"] = year
        exit_frames.append(exit_reasons)
        market = load_nested_yearly_market_csv(_archive_for_year(source, year), year)
        post_exit = _post_exit_diagnostic(leaders, market)
        held_codes = set(exposed_pairs.code)
        summaries.append({
            "year": year,
            "leader_identities": len(leaders),
            "leader_codes_ever_signaled": len(leader_codes),
            "leader_codes_ever_held": len(held_codes),
            "leader_code_hold_rate": len(held_codes) / len(leader_codes) if leader_codes else np.nan,
            "mean_daily_leader_exposure_share": float(daily_out.leader_exposure_share.mean()),
            "capital_day_weighted_leader_exposure_share": float(daily_out.leader_notional.sum() / gross.sum()),
            "average_leader_portfolio_weight": float(daily_out.leader_portfolio_weight.mean()),
            "peak_leader_portfolio_weight": float(daily_out.leader_portfolio_weight.max()),
            "leader_capital_days_ntd": float(daily_out.leader_notional.sum()),
            "nonleader_capital_days_ntd": float(daily_out.nonleader_notional.sum()),
            "new_leader_funding_actions_at_prior_g_cap": len(at_cap),
            "new_leader_codes_funded_at_prior_g_cap": at_cap.code.nunique(),
            "new_leader_notional_funded_at_prior_g_cap": float(at_cap.notional.sum()),
            "capital_reallocated_from_reductions_to_new_leaders": float(reallocated),
            "mean_leader_entry_session_lag": float(episode.entry_session_lag.mean()),
            "median_leader_entry_session_lag": float(episode.entry_session_lag.median()),
            "leader_hold_coverage": float(len(exposed_pairs) / len(active_days)) if len(active_days) else np.nan,
            "mean_code_hold_coverage": float(episode.hold_coverage.mean()),
            "mean_leader_giveback_from_peak": float(leaders.giveback_from_peak.mean()),
            **post_exit,
        })
    return (
        pd.DataFrame(summaries),
        pd.concat(daily_frames, ignore_index=True),
        pd.concat(episode_frames, ignore_index=True),
        pd.concat(exit_frames, ignore_index=True),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--corrected-dir", type=Path, required=True)
    parser.add_argument("--old-yearly", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    trades = label_leaders(pd.read_csv(args.trades, dtype={"code": str}, low_memory=False))
    corrected_yearly_path = args.corrected_dir / "yearly_reset_portfolio_profit_sum.csv"
    events_path = args.corrected_dir / "target_weight_events.csv.gz"
    exposure_path = args.corrected_dir / "daily_code_exposure.csv.gz"
    nav_path = args.corrected_dir / "daily_mark_to_market_nav.csv.gz"
    corrected = pd.read_csv(corrected_yearly_path)
    old = pd.read_csv(args.old_yearly)
    benchmark = pd.read_csv(args.benchmark)
    events = pd.read_csv(events_path, dtype={"code": str})
    exposure = pd.read_csv(exposure_path, dtype={"code": str})
    nav = pd.read_csv(nav_path)
    comparison = build_yearly_comparison(corrected, old, benchmark)
    summary, daily, episodes, exits = build_leader_audit(trades, events, exposure, nav, args.source)
    comparison.to_csv(args.output_dir / "yearly_old_vs_target_weight_vs_0050.csv", index=False)
    summary.to_csv(args.output_dir / "leader_code_exposure_summary.csv", index=False)
    daily.to_csv(args.output_dir / "leader_daily_exposure.csv", index=False)
    episodes.to_csv(args.output_dir / "leader_code_episode_audit.csv", index=False)
    exits.to_csv(args.output_dir / "leader_exit_reason_counts.csv", index=False)
    lineage_paths = [args.trades, corrected_yearly_path, events_path, exposure_path, nav_path, args.old_yearly, args.benchmark]
    manifest = {
        "status": "RESEARCH_EVIDENCE_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "leader_definition": "WITHIN_SIGNAL_YEAR_REALIZED_RETURN_RANK_METHOD_FIRST_PCT_GT_0_90__HINDSIGHT_AUDIT_ONLY",
        "target_years": list(TARGET_YEARS),
        "lineage_sha256": {str(path): sha256(path) for path in lineage_paths},
        "leader_identity_counts": {str(int(row.year)): int(row.leader_identities) for row in summary.itertuples()},
    }
    (args.output_dir / "evidence_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
