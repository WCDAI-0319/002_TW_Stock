"""Assemble W2 same-chain and state-attribution evidence after all replays."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.reconcile_job45_dsm_cash import reconcile

ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
CATALOG = ROOT / "w2_candidate_catalog.csv"
GUARDS = ROOT / "w2_research_guard_matrix.csv"
YEARS = set(range(2017, 2026))


def g_state(cap: float) -> str:
    return "RED" if cap <= 1e-9 else "ORANGE" if cap <= 0.5 + 1e-9 else "YELLOW" if cap < 1 - 1e-9 else "GREEN"


def holdings_by_day(events: pd.DataFrame, nav: pd.DataFrame) -> list[int]:
    by_date = {date: block for date, block in events.groupby("date", sort=False)} if not events.empty else {}
    shares: dict[str, float] = {}
    counts = []
    for date in nav.date:
        for row in by_date.get(date, pd.DataFrame()).itertuples(index=False):
            code = str(row.code).zfill(4)
            direction = 1.0 if row.event_type == "TARGET_INCREASE" else -1.0 if row.event_type == "TARGET_DECREASE" else None
            if direction is None:
                raise ValueError(f"unclassified order event: {row.event_type}")
            shares[code] = shares.get(code, 0.0) + direction * float(row.research_share_quantity)
            if abs(shares[code]) <= 1e-6:
                shares.pop(code)
            elif shares[code] < -1e-6:
                raise ValueError("negative research shares in holdings reconstruction")
        counts.append(len(shares))
    return counts


def build() -> None:
    catalog = pd.read_csv(CATALOG).fillna("")
    guard = pd.read_csv(GUARDS).fillna("")
    if len(catalog) != 14 or set(catalog.candidate_id) != set(guard.candidate_id):
        raise SystemExit("W2 candidate/guard coverage mismatch")
    if any(row.status != "COMPLETE" and not str(row.status).startswith("REJECTED")
           for row in guard.itertuples()):
        raise SystemExit("W2 has unfinished replays")
    by_guard = guard.set_index("candidate_id")
    summary, annual_rows, g_rows, k_rows, cash_rows, code_rows, activity_rows = [], [], [], [], [], [], []
    for item in catalog.itertuples(index=False):
        cid = item.candidate_id
        record = by_guard.loc[cid]
        if record.status != "COMPLETE":
            summary.append({"candidate_id": cid, "status": record.status,
                            "rejection_reason": record.rejection_reason,
                            "ranking_eligible": bool(item.ranking_eligible),
                            "causal_support": item.causal_support})
            continue
        if str(record.guard_pass) != "True":
            raise SystemExit(f"W2 hard guard failed: {cid}")
        replay = Path(record.replay_root) / "replays" / cid
        annual = pd.read_csv(replay / "yearly_metrics.csv")
        if set(annual.year.astype(int)) != YEARS:
            raise SystemExit(f"missing year: {cid}")
        wealth = float(np.prod(1 + annual.yearly_return))
        strongest = annual.loc[annual.yearly_return.idxmax()]
        summary.append({"candidate_id": cid, "status": "COMPLETE", "ranking_eligible": bool(item.ranking_eligible),
                        "causal_support": item.causal_support, "interaction_family": item.interaction_family,
                        "g_interaction_profile": item.g_interaction_profile,
                        "wealth_x": wealth, "geometric_annual": wealth ** (1/9) - 1,
                        "worst_annual_mdd": float(annual.mdd.min()),
                        "strongest_year": int(strongest.year), "strongest_year_return": float(strongest.yearly_return),
                        "ex_strongest_year_wealth_x": wealth / (1 + float(strongest.yearly_return)),
                        "ex_strongest_year_8yr_geometric": (wealth / (1 + float(strongest.yearly_return))) ** (1/8) - 1,
                        "max_total_actions": int(annual.maximum_total_actions_per_day.max()),
                        "total_actions": int(annual.action_count.sum()),
                        "dynamic_weak_exits": int(annual.dynamic_weak_exits.sum()),
                        "cap_shortfall_sessions": int(annual.cap_shortfall_sessions.sum())})
        for year_row in annual.itertuples(index=False):
            annual_rows.append({"candidate_id": cid, "year": int(year_row.year),
                                "yearly_return": float(year_row.yearly_return), "mdd": float(year_row.mdd),
                                "transaction_cost_ntd": float(year_row.transaction_cost_ntd),
                                "mean_effective_holdings": float(year_row.mean_effective_holdings),
                                "action_count": int(year_row.action_count)})
        for year in sorted(YEARS):
            nav = pd.read_csv(replay / "nav" / f"{year}.csv")
            events_path = replay / "events" / f"{year}.csv.gz"
            try:
                events = pd.read_csv(events_path, dtype={"code": str}) if events_path.exists() else pd.DataFrame()
            except pd.errors.EmptyDataError:
                events = pd.DataFrame()
            nav["date"] = nav.date.astype(str)
            if not events.empty:
                events["date"] = events.date.astype(str)
            nav["actual_holding_count"] = holdings_by_day(events, nav)
            nav["g_state"] = nav.g_cap_for_open.map(g_state)
            nav["candidate_id"] = cid
            nav["year"] = year
            nav["intraday_pnl_ntd"] = nav.nav_close - nav.opening_nav
            nav["close_to_close_pnl_ntd"] = nav.nav_close.diff().fillna(nav.nav_close - 1_000_000.0)
            nav["overnight_pnl_ntd"] = nav.close_to_close_pnl_ntd - nav.intraday_pnl_ntd
            cash = reconcile(nav)
            cash_rows.append({"candidate_id": cid, "year": year,
                              "days": len(nav), "reconciled_max_error_ntd": float(cash.reconciliation_error.max()),
                              "mean_g_required_cash_fraction": float((cash.g_required_cash_reconciled / nav.nav_close).mean()),
                              "mean_opportunity_required_cash_fraction": float((cash.opportunity_required_cash_reconciled / nav.nav_close).mean()),
                              "mean_avoidable_idle_cash_fraction": float((cash.avoidable_idle_cash_reconciled / nav.nav_close).mean())})
            for state, block in nav.groupby("g_state"):
                g_rows.append({"candidate_id": cid, "year": year, "g_state": state,
                               "sessions": len(block), "intraday_pnl_ntd": float(block.intraday_pnl_ntd.sum()),
                               "overnight_pnl_ntd": float(block.overnight_pnl_ntd.sum()),
                               "close_to_close_pnl_ntd": float(block.close_to_close_pnl_ntd.sum()),
                               "mean_cap": float(block.g_cap_for_open.mean()),
                               "mean_actual_holdings": float(block.actual_holding_count.mean()),
                               "mean_desired_slots": float(block.desired_slot_count.mean()),
                               "mean_g_utilization": float(block.mean_g_utilization.mean()),
                               "mean_total_actions": float(block.maximum_total_actions_count.mean())})
                for desired, sub in block.groupby("desired_slot_count"):
                    k_rows.append({"candidate_id": cid, "year": year, "g_state": state,
                                   "desired_slots": int(desired), "sessions": len(sub),
                                   "mean_actual_holdings": float(sub.actual_holding_count.mean())})
            activity_rows.append({"candidate_id": cid, "year": year,
                                  "g_downgrade_days": int(nav.g_downgrade.sum()),
                                  "weak_stock_evidence_days": int(nav.weak_stock_evidence.sum()),
                                  "joint_downgrade_weak_days": int((nav.g_downgrade & nav.weak_stock_evidence).sum()),
                                  "slot_expansion_days": int((nav.desired_slot_count > int(item.dynamic_base_slots)).sum()),
                                  "exposure_scaled_days": int((nav.policy_cap_utilization < 1).sum()),
                                  "entry_tightened_days": int((nav.policy_admission_quantile > float(item.entry_pool_quantile)).sum()),
                                  "hold_tightened_days": int((nav.policy_score_drop_ratio < float(item.early_exit_score_drop_ratio)).sum()),
                                  "replacement_hurdle_lowered_days": int((nav.policy_replacement_margin < float(item.dynamic_replacement_margin)).sum()),
                                  "winner_protection_removed_days": int((~nav.policy_protect_strong).sum())})
        codes = pd.read_csv(replay / "code_pnl_attribution.csv.gz", dtype={"code": str})
        for year, block in codes.groupby("year"):
            positive = block.loc[block.captured_price_pnl_ntd.gt(0)]
            if positive.empty:
                continue
            top = positive.sort_values("captured_price_pnl_ntd", ascending=False).iloc[0]
            code_rows.append({"candidate_id": cid, "year": int(year), "top_code": str(top.code).zfill(4),
                              "top_code_gross_pnl_ntd": float(top.captured_price_pnl_ntd),
                              "positive_gross_pnl_ntd": float(positive.captured_price_pnl_ntd.sum()),
                              "top_code_share_positive_gross_pnl": float(top.captured_price_pnl_ntd / positive.captured_price_pnl_ntd.sum())})
    outputs = {
        "w2_candidate_summary.csv": summary, "w2_annual_returns.csv": annual_rows,
        "w2_g_state_attribution.csv": g_rows, "w2_k_distribution_by_g.csv": k_rows,
        "w2_cash_reconciliation.csv": cash_rows, "w2_top_code_attribution.csv": code_rows,
        "w2_policy_activation.csv": activity_rows,
    }
    for name, rows in outputs.items():
        pd.DataFrame(rows).to_csv(ROOT / name, index=False)
    eligible = pd.DataFrame(summary)
    eligible = eligible.loc[eligible.status.eq("COMPLETE") & eligible.ranking_eligible.astype(bool)]
    winner = eligible.sort_values("wealth_x", ascending=False).iloc[0]
    (ROOT / "w2_research_decision.json").write_text(json.dumps({
        "schema_version": 1, "task_id": "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929",
        "status": "DETERMINISTIC_RANKING_PENDING_ROBUSTNESS_AND_INDEPENDENT_REVIEW",
        "primary_kpi": "2017_2025_SAME_CHAIN_WEALTH_AT_10_BPS",
        "ranking_eligible_count": len(eligible), "highest_eligible_candidate": winner.candidate_id,
        "highest_eligible_wealth_x": float(winner.wealth_x), "fixed_v4_baseline_not_replaced": True,
        "uses_2026_outcomes": False, "production_or_freeze_authorized": False,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
