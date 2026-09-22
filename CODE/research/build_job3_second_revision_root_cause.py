"""Materialize no-tuning diagnostic evidence for Job3's second revision.

This runner does not generate a trade rule or a portfolio candidate.  It
joins only frozen Job1 identities to the already-selected OBS10 identities,
then reports descriptive, mechanical, and policy-comparison evidence for the
2017--2025 root-cause review.  The distinction is deliberate: these tables
must not be read as a causal counterfactual or a license to tune G.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


ROOT = Path(__file__).resolve().parents[2]
KEY = ["lane", "tier", "selector_id", "signal_date", "code", "entry_date", "exit_date"]
FOCAL_YEARS = [2019, 2024, 2025]
CONTROL_YEARS = [2020, 2021, 2022, 2023]
DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assert_sealed_2026(frame: pd.DataFrame, column: str) -> None:
    values = pd.to_datetime(frame[column], errors="raise")
    if (values > pd.Timestamp("2025-12-31")).any():
        raise ValueError(f"sealed 2026-or-later observation in {column}")


def _normalise_keys(frame: pd.DataFrame) -> pd.DataFrame:
    missing = set(KEY).difference(frame.columns)
    if missing:
        raise ValueError(f"identity input lacks {sorted(missing)}")
    result = frame.copy()
    for column in ("signal_date", "entry_date", "exit_date"):
        result[column] = pd.to_datetime(result[column], errors="raise")
        assert_sealed_2026(result, column)
    result["code"] = result.code.astype(str).str.zfill(4)
    if result.duplicated(KEY).any():
        raise ValueError("identity input has duplicate frozen keys")
    return result


def join_frozen_to_obs10(frozen: pd.DataFrame, obs10: pd.DataFrame) -> pd.DataFrame:
    """Keep every frozen identity and mark only exact OBS10 key matches."""
    left = _normalise_keys(frozen)
    right = _normalise_keys(obs10)
    joined = left.merge(
        right[KEY].assign(eligible_obs10=True), on=KEY, how="left", validate="one_to_one"
    )
    joined["eligible_obs10"] = joined.eligible_obs10.fillna(False).astype(bool)
    return joined


def _read_identity(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, compression="gzip", parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str})
    return _normalise_keys(frame)


def _year_cohort(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[pd.DataFrame] = []
    for cohort, block in (("ALL_FROZEN", frame), ("OBS10_ELIGIBLE", frame.loc[frame.eligible_obs10]), ("OBS10_EXCLUDED", frame.loc[~frame.eligible_obs10])):
        summary = block.groupby("year", as_index=False).agg(
            identity_count=("code", "size"),
            mean_realized_return=("realized_return", "mean"),
            realized_return_sum=("realized_return", "sum"),
            mean_mfe=("MFE", "mean"),
            mean_mae=("MAE", "mean"),
            mean_giveback_from_peak=("giveback_from_peak", "mean"),
            mean_holding_sessions=("holding_sessions", "mean"),
        )
        summary.insert(1, "cohort", cohort)
        rows.append(summary)
    result = pd.concat(rows, ignore_index=True)
    total = result.loc[result.cohort.eq("ALL_FROZEN"), ["year", "identity_count"]].rename(columns={"identity_count": "all_frozen_count"})
    result = result.merge(total, on="year", how="left", validate="many_to_one")
    result["cohort_fraction_of_frozen"] = result.identity_count / result.all_frozen_count
    return result.sort_values(["year", "cohort"], kind="mergesort")


def _grouped_trades(frame: pd.DataFrame, columns: list[str], output_name: str) -> pd.DataFrame:
    selected = frame.loc[frame.eligible_obs10].copy()
    selected["positive_mfe_capture_ratio"] = (selected.realized_return / selected.MFE).where(selected.MFE > 0)
    grouped = selected.groupby(["year", *columns], dropna=False, as_index=False).agg(
        identity_count=("code", "size"),
        winner_count=("realized_return", lambda values: int((values > 0).sum())),
        loser_count=("realized_return", lambda values: int((values <= 0).sum())),
        mean_realized_return=("realized_return", "mean"),
        realized_return_sum=("realized_return", "sum"),
        mean_mfe=("MFE", "mean"),
        mean_giveback_from_peak=("giveback_from_peak", "mean"),
        mean_positive_mfe_capture_ratio=("positive_mfe_capture_ratio", "mean"),
        mean_holding_sessions=("holding_sessions", "mean"),
    )
    grouped.insert(1, "attribution_dimension", output_name)
    return grouped.sort_values(["year", *columns], kind="mergesort")


def _entry_timing(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.loc[frame.eligible_obs10].copy()
    result["calendar_days_signal_to_entry"] = (result.entry_date - result.signal_date).dt.days
    return result.groupby(["year", "calendar_days_signal_to_entry"], as_index=False).agg(
        identity_count=("code", "size"),
        share_of_year=("code", lambda values: len(values) / len(result.loc[result.year.eq(result.loc[values.index, "year"].iloc[0])])),
    ).sort_values(["year", "calendar_days_signal_to_entry"], kind="mergesort")


def _archive_for_year(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def _entry_market_diagnostics(frame: pd.DataFrame, source: Path) -> pd.DataFrame:
    """Measure the retained first-tradable-open gap; it is diagnostic only."""
    rows: list[pd.DataFrame] = []
    selected = frame.loc[frame.eligible_obs10].copy()
    for year in sorted(selected.year.unique()):
        trades = selected.loc[selected.year.eq(year)].copy()
        market = load_nested_yearly_market_csv(_archive_for_year(source, int(year)), int(year))
        market["date"] = pd.to_datetime(market.date, errors="raise")
        assert_sealed_2026(market, "date")
        market["code"] = market.code.astype(str).str.zfill(4)
        signal_close = market[["date", "code", "close"]].rename(columns={"date": "signal_date", "close": "signal_close"})
        entry_open = market[["date", "code", "open"]].rename(columns={"date": "entry_date", "open": "entry_open"})
        joined = trades.merge(signal_close, on=["signal_date", "code"], how="left", validate="many_to_one").merge(entry_open, on=["entry_date", "code"], how="left", validate="many_to_one")
        if joined[["signal_close", "entry_open"]].isna().any().any():
            raise ValueError(f"missing source-backed entry path for {year}")
        if not (joined.entry_price - joined.entry_open).abs().le(1e-9).all():
            raise ValueError(f"frozen entry price mismatch for {year}")
        joined["signal_to_entry_open_return"] = joined.entry_open / joined.signal_close - 1.0
        rows.append(joined)
    combined = pd.concat(rows, ignore_index=True)
    return combined.groupby("year", as_index=False).agg(
        identity_count=("code", "size"),
        mean_signal_to_entry_open_return=("signal_to_entry_open_return", "mean"),
        median_signal_to_entry_open_return=("signal_to_entry_open_return", "median"),
        gap_up_count=("signal_to_entry_open_return", lambda values: int((values > 0).sum())),
        gap_down_count=("signal_to_entry_open_return", lambda values: int((values < 0).sum())),
        mean_mfe=("MFE", "mean"),
        mean_realized_return=("realized_return", "mean"),
        mean_peak_giveback=("giveback_from_peak", "mean"),
    )


def _interaction_identifiability(joined: pd.DataFrame, obs10: pd.DataFrame, policy: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([
        {"interaction": "Alpha x G", "available_fields": "lane,tier,signal_date,g_state,current_cap,realized_return", "status": "DESCRIPTIVE_ONLY", "reason": "signal-time state conditions the opportunity set; no orthogonal G counterfactual"},
        {"interaction": "Alpha x liquidity", "available_fields": "exact frozen-to-OBS10 identity membership and realized path", "status": "BUNDLED_POLICY_ONLY", "reason": "eligibility changes cash, overlap and opportunity set; no isolated alpha causal estimate"},
        {"interaction": "Entry x Exit", "available_fields": "signal/entry/exit dates, MFE, MAE, realized return, exit reason", "status": "DESCRIPTIVE_ONLY", "reason": "no alternate executable entry or exit path is retained"},
        {"interaction": "G x Allocation/Sizing", "available_fields": "current_cap,m_score,allocation_fraction,max_position_share,sized_allocation_fraction", "status": "MECHANICAL_ONLY", "reason": "selected baseline has m_score=1 and equal sized allocation; no separate executable ablation"},
        {"interaction": "liquidity x utilization", "available_fields": "four policy yearly NAV, utilization and idle cash", "status": "BUNDLED_POLICY_ONLY", "reason": "policy replay is deterministic but changes downstream cash path"},
        {"interaction": "Exit x regime", "available_fields": "exit reason and signal-time state only", "status": "UNIDENTIFIED", "reason": "no exit-time G state is retained"},
        {"interaction": "Alpha x G x liquidity", "available_fields": "signal-time lane/tier/state plus policy replay", "status": "UNIDENTIFIED", "reason": "no factorial variation; components cannot be non-additively apportioned"},
    ])


def _g_signal_table(obs10: pd.DataFrame) -> pd.DataFrame:
    result = obs10.copy()
    result["year"] = result.signal_date.dt.year
    return result.groupby(["year", "g_state", "current_cap"], dropna=False, as_index=False).agg(
        identity_count=("code", "size"),
        mean_realized_return=("realized_return", "mean"),
        realized_return_sum=("realized_return", "sum"),
        mean_mfe=("MFE", "mean"),
        mean_giveback_from_peak=("giveback_from_peak", "mean"),
    ).sort_values(["year", "g_state"], kind="mergesort")


def _daily_g_execution(nav: pd.DataFrame, g: pd.DataFrame) -> pd.DataFrame:
    nav = nav.copy()
    nav["date"] = pd.to_datetime(nav.date, errors="raise")
    assert_sealed_2026(nav, "date")
    g = g.copy()
    g["decision_date"] = pd.to_datetime(g.decision_date, errors="raise")
    assert_sealed_2026(g, "decision_date")
    # The frozen portfolio applies a decision made on the preceding observed
    # session at the next session's open.  Attribute opening-cap mechanics to
    # that prior decision, never to the same-day close-state observation.
    nav = nav.sort_values("date", kind="mergesort").reset_index(drop=True)
    nav["prior_decision_date"] = nav.date.shift(1)
    joined = nav.merge(
        g[["decision_date", "g_state", "current_cap"]],
        left_on="prior_decision_date",
        right_on="decision_date",
        how="left",
        validate="many_to_one",
    )
    first_year_session = joined.date.eq(joined.groupby("year").date.transform("min"))
    comparable = joined.current_cap.notna() & ~first_year_session
    if not (joined.loc[comparable, "g_cap_for_open"] - joined.loc[comparable, "current_cap"]).abs().le(1e-12).all():
        raise ValueError("opening G cap does not match the prior decision")
    # Yearly-reset replay deliberately starts every calendar year unexposed.
    joined.loc[first_year_session, "g_state"] = "YEARLY_RESET_NO_PRIOR_DECISION"
    joined.loc[first_year_session, "current_cap"] = 0.0
    warmup_unavailable = joined.g_state.isna()
    joined.loc[warmup_unavailable, "g_state"] = "G_WARMUP_UNAVAILABLE"
    joined.loc[warmup_unavailable, "current_cap"] = 0.0
    joined["gross_utilization_at_open"] = joined.gross_open / joined.opening_nav
    joined["idle_cash"] = joined.cash_close / joined.nav_close
    return joined.groupby(["year", "g_state", "g_cap_for_open"], dropna=False, as_index=False).agg(
        sessions=("date", "size"),
        mean_gross_utilization_at_open=("gross_utilization_at_open", "mean"),
        mean_idle_cash=("idle_cash", "mean"),
        entry_notional=("entry_notional", "sum"),
        cap_reduction_notional=("cap_reduction_notional", "sum"),
        locked_exposure_session_count=("locked_exposure_open", lambda values: int((values > 1e-5).sum())),
        maximum_locked_exposure=("locked_exposure_open", "max"),
    ).sort_values(["year", "g_state"], kind="mergesort")


def _annual_policy_comparison(benchmark: pd.DataFrame, portfolio_root: Path) -> pd.DataFrame:
    benchmark = benchmark.rename(columns={"year_end_value_ntd": "benchmark_year_end_value", "total_return": "benchmark_return", "mdd": "benchmark_mdd"})
    policy_paths = {
        "OBSERVABLE_10D_FROZEN": portfolio_root / "portfolio_nav_forced_exit_obs10_20260921_v1/yearly_reset_portfolio_profit_sum.csv",
        "NO_FILTER": portfolio_root / "portfolio_nav_forced_exit_nofilter_20260921_v1/yearly_reset_portfolio_profit_sum.csv",
        "OBSERVABLE_5D": portfolio_root / "portfolio_nav_forced_exit_obs5_20260921_v1/yearly_reset_portfolio_profit_sum.csv",
        "OBSERVABLE_20D": portfolio_root / "portfolio_nav_forced_exit_obs20_20260921_v1/yearly_reset_portfolio_profit_sum.csv",
    }
    result: list[pd.DataFrame] = []
    for policy_id, path in policy_paths.items():
        annual = pd.read_csv(path)
        if not annual.year.between(2017, 2025).all():
            raise ValueError(f"sealed year in {path}")
        annual = annual.merge(benchmark, on="year", how="inner", validate="one_to_one")
        annual["policy_id"] = policy_id
        annual["excess_return_vs_0050"] = annual.yearly_return - annual.benchmark_return
        annual["excess_wealth_vs_0050_ntd"] = annual.year_end_value - annual.benchmark_year_end_value
        result.append(annual)
    return pd.concat(result, ignore_index=True).sort_values(["year", "policy_id"], kind="mergesort")


def build(*, frozen_path: Path, obs10_path: Path, annual_path: Path, daily_nav_path: Path, daily_g_path: Path, benchmark_path: Path, portfolio_root: Path, output_dir: Path, source: Path = DEFAULT_SOURCE) -> dict[str, object]:
    frozen = _read_identity(frozen_path)
    obs10 = _read_identity(obs10_path)
    joined = join_frozen_to_obs10(frozen, obs10)
    joined["year"] = joined.signal_date.dt.year
    if not joined.year.between(2017, 2025).all():
        raise ValueError("frozen identities outside 2017-2025")
    output_dir.mkdir(parents=True, exist_ok=True)
    _year_cohort(joined).to_csv(output_dir / "yearly_frozen_vs_obs10_cohort.csv", index=False)
    _grouped_trades(joined, ["lane", "tier"], "LANE_TIER").to_csv(output_dir / "yearly_selected_lane_tier.csv", index=False)
    _grouped_trades(joined, ["exit_reason"], "EXIT_REASON").to_csv(output_dir / "yearly_selected_exit_reason.csv", index=False)
    _entry_timing(joined).to_csv(output_dir / "yearly_selected_entry_calendar_lag.csv", index=False)
    _entry_market_diagnostics(joined, source).to_csv(output_dir / "yearly_selected_entry_market_diagnostics.csv", index=False)
    _g_signal_table(obs10).to_csv(output_dir / "yearly_selected_signal_g_state.csv", index=False)
    annual = pd.read_csv(annual_path)
    if not annual.year.between(2017, 2025).all():
        raise ValueError("sealed year in annual NAV")
    annual.to_csv(output_dir / "yearly_frozen_portfolio_execution.csv", index=False)
    nav = pd.read_csv(daily_nav_path, compression="gzip")
    g = pd.read_csv(daily_g_path)
    _daily_g_execution(nav, g).to_csv(output_dir / "yearly_g_execution_mechanical.csv", index=False)
    benchmark = pd.read_csv(benchmark_path)
    if not benchmark.year.between(2017, 2025).all():
        raise ValueError("sealed year in benchmark")
    policy = _annual_policy_comparison(benchmark, portfolio_root)
    policy.to_csv(output_dir / "yearly_liquidity_policy_comparison.csv", index=False)
    _interaction_identifiability(joined, obs10, policy).to_csv(output_dir / "interaction_identifiability_matrix.csv", index=False)
    manifest = {
        "status": "JOB3_SECOND_REVISION_S0_S4_NO_TUNING_DIAGNOSTIC_EVIDENCE_COMPLETE",
        "purpose": "diagnosis only; no candidate, rule, G change, or performance promotion",
        "focal_years": FOCAL_YEARS,
        "control_years": CONTROL_YEARS,
        "uses_2026_outcomes": False,
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "causal_boundary": "Cohort, signal-state, G/execution and policy tables are descriptive or mechanical unless an explicit frozen-policy comparison identifies a causal policy result.",
        "input_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in [frozen_path, obs10_path, annual_path, daily_nav_path, daily_g_path, benchmark_path]},
        "market_archive_sha256": {path.name: sha256(path) for path in [_archive_for_year(source, 2017), _archive_for_year(source, 2022)]},
        "frozen_identity_count": int(len(joined)),
        "obs10_identity_count": int(joined.eligible_obs10.sum()),
        "obs10_excluded_identity_count": int((~joined.eligible_obs10).sum()),
    }
    (output_dir / "job3_second_revision_root_cause_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frozen-path", type=Path, default=ROOT / "DATA/derived/job1_final/job80r_final_research_contract_20260915/retained_policy_trade_ledger.csv.gz")
    parser.add_argument("--obs10-path", type=Path, default=ROOT / "DATA/derived/job3_attribution/rebuilt_obs10_liquidity_20260921_v1/observable_10d_signal_ledger.csv.gz")
    parser.add_argument("--annual-path", type=Path, default=ROOT / "DATA/derived/job2_block_g/portfolio_nav_forced_exit_obs10_20260921_v1/yearly_reset_portfolio_profit_sum.csv")
    parser.add_argument("--daily-nav-path", type=Path, default=ROOT / "DATA/derived/job2_block_g/portfolio_nav_forced_exit_obs10_20260921_v1/daily_mark_to_market_nav.csv.gz")
    parser.add_argument("--daily-g-path", type=Path, default=ROOT / "DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay/daily_g_ledger_2017_2025.csv")
    parser.add_argument("--benchmark-path", type=Path, default=ROOT / "DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv")
    parser.add_argument("--portfolio-root", type=Path, default=ROOT / "DATA/derived/job2_block_g")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(**vars(args)), indent=2))
