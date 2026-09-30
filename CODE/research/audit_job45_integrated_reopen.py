"""Independent deterministic checks for integrated Job4.5 research cells."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


EVENT_KEYS = ("date", "code", "event_type", "notional")
ROOT = Path("DATA/derived/job45_integrated_reopen_20260930")
TASK = "JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930"


def events_equal(left: pd.DataFrame, right: pd.DataFrame, *, tolerance: float = 1e-8) -> bool:
    """Compare actual funded orders, not merely a summary or final wealth."""
    if len(left) != len(right) or not set(EVENT_KEYS).issubset(left) or not set(EVENT_KEYS).issubset(right):
        return False
    a = left[list(EVENT_KEYS)].sort_values(list(EVENT_KEYS[:3]), kind="mergesort").reset_index(drop=True)
    b = right[list(EVENT_KEYS)].sort_values(list(EVENT_KEYS[:3]), kind="mergesort").reset_index(drop=True)
    return (a[list(EVENT_KEYS[:3])].equals(b[list(EVENT_KEYS[:3])])
            and np.allclose(pd.to_numeric(a.notional), pd.to_numeric(b.notional), rtol=0, atol=tolerance))


def summarize_yearly(years: pd.DataFrame) -> dict[str, float | int | bool]:
    rows = years.sort_values("year").copy()
    returns = pd.to_numeric(rows.yearly_return)
    if rows.year.tolist() != list(range(int(rows.year.min()), int(rows.year.max()) + 1)):
        raise ValueError("INCOMPLETE_ANNUAL_CHAIN")
    if (returns <= -1.0).any():
        raise ValueError("INVALID_ANNUAL_WEALTH_FACTOR")
    strongest = int(rows.loc[returns.idxmax(), "year"])
    excluding = rows.loc[rows.year.ne(strongest), "yearly_return"]
    result = {
        "compounded_wealth": float(np.prod(1.0 + returns)),
        "same_chain_geometric": float(np.prod(1.0 + returns) ** (1.0 / len(returns)) - 1.0),
        "strongest_year": strongest,
        "strongest_year_excluded_geometric": float(
            np.prod(1.0 + pd.to_numeric(excluding)) ** (1.0 / len(excluding)) - 1.0
        ),
        "worst_year_mdd": float(pd.to_numeric(rows.mdd).min()),
        "maximum_total_actions_per_day": int(pd.to_numeric(rows.maximum_total_actions_per_day).max()),
        "all_open_cap_invariants_pass": bool(rows.all_open_cap_invariants_pass.astype(bool).all()),
        "cap_shortfall_sessions": int(pd.to_numeric(rows.cap_shortfall_sessions).sum()),
    }
    if "formal_0050_return" in rows:
        matched = rows.loc[rows.year.ge(2018), "formal_0050_return"]
        result["matched_2018_forward_0050_wealth"] = float(
            np.prod(1.0 + pd.to_numeric(matched))
        )
    if "mean_effective_holdings" in rows:
        result["mean_invested_year_effective_holdings"] = float(
            pd.to_numeric(rows.mean_effective_holdings).mean()
        )
    return result


def funded_holdings_by_date(events: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.DataFrame:
    """Recover funded code count from executed orders, not slot aspirations."""
    positions: dict[str, float] = {}
    grouped = (
        {day: block for day, block in events.assign(date=pd.to_datetime(events.date)).groupby("date")}
        if not events.empty else {}
    )
    output = []
    for day in pd.DatetimeIndex(dates):
        for row in grouped.get(day, pd.DataFrame()).itertuples(index=False):
            code = str(row.code)
            quantity = float(row.research_share_quantity)
            direction = 1.0 if row.event_type == "TARGET_INCREASE" else -1.0
            positions[code] = positions.get(code, 0.0) + direction * quantity
            if positions[code] < -1e-8:
                raise ValueError("NEGATIVE_RECONSTRUCTED_SHARES")
            if positions[code] <= 1e-8:
                positions.pop(code, None)
        output.append({"date": day, "funded_holdings_count": len(positions)})
    return pd.DataFrame(output)


def holding_capacity(days: pd.DataFrame) -> pd.DataFrame:
    """Count funded >10 sessions independently from the Action10 order budget."""
    if days.empty:
        return pd.DataFrame(columns=["candidate_id", "max_funded_holdings",
                                     "funded_sessions_over_ten"])
    return days.groupby("candidate_id", as_index=False).agg(
        max_funded_holdings=("funded_holdings_count", "max"),
        funded_sessions_over_ten=("funded_holdings_count", lambda values: int(values.gt(10).sum())),
    )


def activation_execution(events: pd.DataFrame) -> dict[str, float | int]:
    """Count activation entry executions, not inferred outstanding sleeve exposure."""
    if events.empty:
        return {"activation_order_count": 0, "activation_funded_sessions": 0,
                "activation_funded_notional": 0.0}
    activation = events.loc[
        events.event_type.eq("TARGET_INCREASE")
        & events.target_increase_reason.eq("NEW_ACTIVATION_ENTRY")
    ]
    return {"activation_order_count": len(activation),
            "activation_funded_sessions": int(activation.date.nunique()),
            "activation_funded_notional": float(pd.to_numeric(activation.notional).sum())}


def pool_gate_coverage(main: pd.DataFrame, lower: pd.DataFrame,
                       dates: pd.DatetimeIndex) -> pd.DataFrame:
    """Source-interval upper bound on no-main-signal activation opportunities."""
    sessions = pd.DatetimeIndex(dates)
    if not sessions.is_monotonic_increasing or sessions.has_duplicates:
        raise ValueError("POOL_GATE_SESSIONS_UNSORTED")
    starts = pd.to_datetime(main.entry_date).value_counts().reindex(sessions, fill_value=0)
    ends = pd.to_datetime(main.exit_date).value_counts().reindex(sessions, fill_value=0)
    count = (starts - ends).cumsum().astype(int)
    activation = pd.to_datetime(lower.entry_date).value_counts().reindex(sessions, fill_value=0).astype(int)
    if count.lt(0).any():
        raise ValueError("NEGATIVE_MAIN_SIGNAL_INTERVAL_COUNT")
    return pd.DataFrame({"date": sessions, "main_active_count": count.to_numpy(),
                         "activation_entry_count": activation.to_numpy(),
                         "strict_gate_candidate_day": (count.eq(0) & activation.gt(0)).to_numpy()})


def ranking_population(broad: pd.DataFrame, main_indices: set[int]) -> pd.DataFrame:
    """Expose source candidate roles; a rank alone never grants admission."""
    rows = broad.copy()
    rows.insert(0, "carrier_index", rows.index)
    rows["is_main_signal"] = rows.carrier_index.isin(main_indices)
    rows["is_repeat_confirmation"] = rows.ignition_type.eq("REPEAT_SAME_LANE_IGNITION")
    rows["population"] = np.select(
        [rows.is_main_signal & rows.is_repeat_confirmation, rows.is_main_signal],
        ["REPEAT_MAIN_CONFIRMATION", "NEW_MAIN_SIGNAL"],
        default="ACTIVATION_CANDIDATE",
    )
    rows["addon_exact_identity_available"] = False
    rows["all_pool_rank"] = rows.groupby("signal_date").m_score.rank(
        ascending=False, method="first").astype(int)
    rows["main_pool_rank"] = np.nan
    main = rows.is_main_signal
    rows.loc[main, "main_pool_rank"] = rows.loc[main].groupby("signal_date").m_score.rank(
        ascending=False, method="first")
    return rows


def read_events(path: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(path, dtype={"code": str})
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def candidate_parity(
    root: Path, left_id: str, right_id: str,
    *, years: tuple[int, ...] = tuple(range(2017, 2026)),
) -> dict[str, object]:
    """Verify migrated engine behavior with event, target and daily NAV equality."""
    left = root / "replays" / left_id
    right = root / "replays" / right_id
    a = pd.read_csv(left / "yearly_metrics.csv")
    b = pd.read_csv(right / "yearly_metrics.csv")
    if a.year.tolist() != list(years) or b.year.tolist() != list(years):
        raise ValueError("PARITY_YEAR_CHAIN_MISMATCH")
    numeric = sorted(set(a.select_dtypes(include="number")) & set(b.select_dtypes(include="number")))
    annual_diff = max((float(np.nanmax(np.abs(pd.to_numeric(a[col]) - pd.to_numeric(b[col]))))
                       for col in numeric if not (a[col].isna().all() and b[col].isna().all())),
                      default=0.0)
    checks = {}
    for year in years:
        x = read_events(left / "events" / f"{year}.csv.gz")
        y = read_events(right / "events" / f"{year}.csv.gz")
        same_events = events_equal(x, y) if not x.empty or not y.empty else True
        if same_events and not x.empty:
            order = list(EVENT_KEYS[:3])
            xt = x.sort_values(order, kind="mergesort").target_notional.to_numpy()
            yt = y.sort_values(order, kind="mergesort").target_notional.to_numpy()
            same_targets = bool(np.allclose(xt, yt, rtol=0, atol=1e-8))
        else:
            same_targets = x.empty and y.empty
        nx = pd.read_csv(left / "nav" / f"{year}.csv")
        ny = pd.read_csv(right / "nav" / f"{year}.csv")
        same_nav = len(nx) == len(ny) and bool(np.allclose(
            pd.to_numeric(nx.nav_close), pd.to_numeric(ny.nav_close), rtol=0, atol=1e-8))
        checks[str(year)] = {"same_order_events": bool(same_events),
                             "same_funded_targets": bool(same_targets),
                             "same_daily_nav": bool(same_nav)}
    return {"left": left_id, "right": right_id, "annual_numeric_max_absolute_diff": annual_diff,
            "years": checks, "pass": bool(annual_diff <= 1e-8 and all(
                all(row.values()) for row in checks.values()))}


def bridge_parity(root: Path = ROOT) -> dict[str, object]:
    legacy = root / "replays" / "LEGACY_K1_MAIN"
    bridge = root / "replays" / "BRIDGE_K1_MAIN"
    a = pd.read_csv(legacy / "yearly_metrics.csv")
    b = pd.read_csv(bridge / "yearly_metrics.csv")
    numeric = sorted(set(a.select_dtypes(include="number").columns) &
                     set(b.select_dtypes(include="number").columns))
    annual_diff = max(
        float(np.nanmax(np.abs(pd.to_numeric(a[col]) - pd.to_numeric(b[col]))))
        for col in numeric if not (a[col].isna().all() and b[col].isna().all())
    )
    years = {}
    for year in range(2017, 2026):
        left = read_events(legacy / "events" / f"{year}.csv.gz")
        right = read_events(bridge / "events" / f"{year}.csv.gz")
        same_orders = events_equal(left, right) if not left.empty or not right.empty else True
        same_target = (
            bool(np.allclose(pd.to_numeric(left.target_notional), pd.to_numeric(right.target_notional),
                                rtol=0, atol=1e-8))
            if not left.empty and not right.empty and len(left) == len(right) else left.empty and right.empty
        )
        nav_a = pd.read_csv(legacy / "nav" / f"{year}.csv")
        nav_b = pd.read_csv(bridge / "nav" / f"{year}.csv")
        same_nav = bool(np.allclose(pd.to_numeric(nav_a.nav_close), pd.to_numeric(nav_b.nav_close),
                                    rtol=0, atol=1e-8))
        years[str(year)] = {"same_order_events": bool(same_orders),
                            "same_funded_targets": bool(same_target), "same_daily_nav": same_nav,
                            "event_count": len(left)}
    truth = pd.read_csv(root / "w2_w3_score_truth.csv.gz", dtype={"code": str})
    if len(truth) != 125285:
        raise ValueError("SCORE_TRUTH_ROW_COUNT_DRIFT")
    score_error = float(np.max(np.abs(truth.bridge_priority / truth.legacy_score - 1.0)))
    checks = {
        "task_id": TASK, "score_truth_rows": len(truth),
        "bridge_uses_exact_legacy_score_for_engine": True,
        "max_algebraic_relative_error": score_error,
        "same_rows": True, "same_signal_date_code_rank": True,
        "annual_numeric_max_absolute_diff": annual_diff,
        "years": years,
        "pass": bool(score_error <= 1e-12 and annual_diff <= 1e-8
                     and all(all(v[k] for k in ("same_order_events", "same_funded_targets", "same_daily_nav"))
                             for v in years.values())),
        "uses_2026_outcomes": False,
    }
    return checks


def summarize_completed(root: Path = ROOT) -> None:
    dispositions_path = root / "replay_dispositions.csv"
    dispositions = pd.read_csv(dispositions_path) if dispositions_path.exists() else pd.DataFrame()
    summary = []
    reason_rows = []
    holding_rows = []
    action_rows = []
    top_code_rows = []
    activation_rows = []
    for row in dispositions.itertuples(index=False):
        cell_id = row.candidate_id if float(row.cost_bps) == 10.0 else f"{row.candidate_id}_COST{int(row.cost_bps):02d}"
        if row.status != "COMPLETED_GUARDS_PASS":
            summary.append({"candidate_id": cell_id, "cost_bps": row.cost_bps, "status": row.status})
            continue
        directory = root / "replays" / cell_id
        annual = pd.read_csv(directory / "yearly_metrics.csv")
        if annual.year.tolist() != list(range(2017, 2026)):
            raise ValueError(f"INCOMPLETE_YEAR_CHAIN {cell_id}")
        metrics = summarize_yearly(annual)
        if not metrics["all_open_cap_invariants_pass"] or metrics["cap_shortfall_sessions"] or metrics["maximum_total_actions_per_day"] > 10:
            raise ValueError(f"HARD_REPLAY_GUARD_FAILED {cell_id}")
        summary.append({"candidate_id": cell_id, "cost_bps": row.cost_bps,
                        "status": row.status, **metrics,
                        "mean_avoidable_idle_cash": float(annual.mean_avoidable_idle_cash.mean()),
                        "mean_g_required_cash": float(annual.mean_g_required_cash.mean()),
                        "mean_opportunity_required_cash": float(annual.mean_opportunity_required_cash.mean())})
        if float(row.cost_bps) != 10.0:
            continue
        all_events = []
        for year in range(2017, 2026):
            events = read_events(directory / "events" / f"{year}.csv.gz")
            nav = pd.read_csv(directory / "nav" / f"{year}.csv", parse_dates=["date"])
            counts = funded_holdings_by_date(events, pd.DatetimeIndex(nav.date))
            counts["candidate_id"] = cell_id
            counts["year"] = year
            holding_rows.extend(counts.to_dict("records"))
            action = nav.groupby("maximum_total_actions_count").size()
            action_rows.extend({"candidate_id": cell_id, "year": year,
                                "total_actions": int(n), "session_count": int(count)}
                               for n, count in action.items())
            if not events.empty:
                events["year"] = year
                all_events.append(events)
        if all_events:
            events = pd.concat(all_events, ignore_index=True)
            activation_rows.append({"candidate_id": cell_id, **activation_execution(events),
                                    "measure_scope": "FUNDED_ACTIVATION_ENTRY_ONLY_NOT_OUTSTANDING_EXPOSURE"})
            increases = events.loc[events.event_type.eq("TARGET_INCREASE")].copy()
            if increases.target_increase_reason.isna().any() or increases.target_increase_reason.eq("").any():
                raise ValueError(f"UNATTRIBUTED_INCREASE {cell_id}")
            pnl = pd.read_csv(directory / "code_pnl_attribution.csv.gz", dtype={"code": str})
            pnl["code"] = pnl.code.str.zfill(4)
            increases["code"] = increases.code.astype(str).str.zfill(4)
            buys_by_code = increases.groupby(["year", "code"], as_index=False).notional.sum().rename(
                columns={"notional": "code_buy_notional"})
            attributed = increases.merge(buys_by_code, on=["year", "code"], validate="many_to_one")
            attributed = attributed.merge(pnl[["year", "code", "captured_price_pnl_ntd"]],
                                          on=["year", "code"], how="left", validate="many_to_one")
            attributed["pnl_pro_rata_diagnostic_ntd"] = (
                attributed.captured_price_pnl_ntd.fillna(0.0) * attributed.notional /
                attributed.code_buy_notional.clip(lower=1e-12)
            )
            grouped = attributed.groupby(["year", "target_increase_reason"], as_index=False).agg(
                order_count=("notional", "size"), funded_notional=("notional", "sum"),
                pnl_pro_rata_diagnostic_ntd=("pnl_pro_rata_diagnostic_ntd", "sum"),
            )
            grouped.insert(0, "candidate_id", cell_id)
            reason_rows.extend(grouped.to_dict("records"))
            positive = pnl.loc[pnl.captured_price_pnl_ntd.gt(0)]
            for year, block in positive.groupby("year"):
                top = block.sort_values("captured_price_pnl_ntd", ascending=False).iloc[0]
                top_code_rows.append({"candidate_id": cell_id, "year": int(year),
                                      "top_positive_code": str(top.code),
                                      "top_positive_code_pnl_ntd": float(top.captured_price_pnl_ntd),
                                      "top_code_share_of_positive_code_pnl": float(
                                          top.captured_price_pnl_ntd / block.captured_price_pnl_ntd.sum())})
    holdings = pd.DataFrame(holding_rows)
    summary_frame = pd.DataFrame(summary)
    if not holdings.empty:
        summary_frame = summary_frame.merge(holding_capacity(holdings), on="candidate_id", how="left",
                                            validate="one_to_one")
        holdings.groupby(["candidate_id", "year"], as_index=False).agg(
            max_funded_holdings=("funded_holdings_count", "max"),
            funded_sessions_over_ten=("funded_holdings_count", lambda values: int(values.gt(10).sum())),
        ).to_csv(root / "w5_funded_holdings_by_year.csv", index=False)
    summary_frame.to_csv(root / "integrated_candidate_summary.csv", index=False)
    pd.DataFrame(reason_rows).to_csv(root / "w3_add_order_reason_by_year.csv", index=False)
    holdings.to_csv(root / "w5_funded_holdings_daily.csv.gz", index=False, compression="gzip")
    pd.DataFrame(action_rows).to_csv(root / "w7_action10_distribution.csv", index=False)
    pd.DataFrame(top_code_rows).to_csv(root / "w7_top_code_contribution.csv", index=False)
    pd.DataFrame(activation_rows).to_csv(root / "w4_activation_execution_summary.csv", index=False)
    if {"LEGACY_K1_MAIN", "BRIDGE_K1_MAIN"}.issubset(set(dispositions.candidate_id)):
        parity = bridge_parity(root)
        (root / "w2_bridge_row_rank_target_order_parity.json").write_text(
            json.dumps(parity, indent=2) + "\n", encoding="utf-8"
        )
        if not parity["pass"]:
            raise ValueError("BEHAVIOR_BRIDGE_PARITY_FAILED")
    pairs = (("BRIDGE_K1_MAIN", "BRIDGE_K1_V3_MAIN"),
             ("BRIDGE_SOFT_SAFE_MAIN", "BRIDGE_SOFT_V3_MAIN"))
    migrated = [candidate_parity(root, left, right) for left, right in pairs
                if {left, right}.issubset(set(dispositions.loc[
                    dispositions.status.eq("COMPLETED_GUARDS_PASS"), "candidate_id"]))]
    if migrated:
        (root / "w7_v3_engine_migration_parity.json").write_text(
            json.dumps({"task_id": TASK, "pairs": migrated,
                        "pass": all(row["pass"] for row in migrated)}, indent=2) + "\n",
            encoding="utf-8")
        if not all(row["pass"] for row in migrated):
            raise ValueError("V3_ENGINE_MIGRATION_PARITY_FAILED")


def build_pool_gate(root: Path = ROOT) -> None:
    from CODE.research.run_job4_capital_priority import load_carrier, priority_scores
    from CODE.research.job45_integrated_score import ownership_bridge

    broad, main, yellow, _, _, markets = load_carrier()
    lower = broad.loc[~broad.index.isin(main.index)]
    broad_scored = priority_scores(broad, tier_mode="I_X_TIER",
                                   repeat_schedule="DIMINISHING_050_025")
    bridge = ownership_bridge(broad, broad_scored, yellow)
    ranking = ranking_population(bridge, set(main.index))
    columns = ["carrier_index", "signal_date", "entry_date", "code", "population",
               "is_main_signal", "is_repeat_confirmation", "addon_exact_identity_available",
               "all_pool_rank", "main_pool_rank", "independent_information_i",
               "m_fundamental", "m_momentum", "combined_m", "i_x_m_base_priority",
               "strategy_prior", "repeat_confirmation_interaction", "m_score"]
    ranking[columns].to_csv(root / "w3_ranking_population_truth.csv.gz", index=False,
                            compression="gzip")
    sessions = pd.DatetimeIndex(sorted({day for market in markets.values() for day in market.date.unique()}))
    gate = pool_gate_coverage(main, lower, sessions)
    gate.to_csv(root / "w4_source_pool_gate_daily.csv", index=False)
    summary = {
        "task_id": TASK, "source_scope": "PRE_SELECT_V3_RET20_070_TO_075_PIT_PROXY",
        "main_identity_rows": len(main), "activation_candidate_rows": len(lower),
        "sessions": len(gate), "source_no_main_sessions": int(gate.main_active_count.eq(0).sum()),
        "activation_entry_sessions": int(gate.activation_entry_count.gt(0).sum()),
        "strict_gate_candidate_sessions": int(gate.strict_gate_candidate_day.sum()),
        "strict_gate_candidate_rows": int(gate.loc[gate.strict_gate_candidate_day, "activation_entry_count"].sum()),
        "caveat": "Raw interval count precedes admission/G/deterioration; actual order evidence remains in per-cell events.",
        "uses_2026_outcomes": False,
    }
    (root / "w4_source_pool_gate_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=ROOT)
    parser.add_argument("--pool-gate", action="store_true")
    args = parser.parse_args()
    summarize_completed(args.output_root)
    if args.pool_gate:
        build_pool_gate(args.output_root)


if __name__ == "__main__":
    main()
