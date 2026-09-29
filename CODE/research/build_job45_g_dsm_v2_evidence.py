"""Build the preregistered six-cell W2 semantic-repair evidence package."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.build_job45_g_dsm_w2_evidence import g_state, holdings_by_day
from CODE.research.reconcile_job45_dsm_cash import reconcile


ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
GUARD = ROOT / "w2_v2_guard_matrix.csv"
EXPECTED = {
    "W2_K1_CONTROL", "W2_K_ORANGE2_CONTRACT", "W2_K_DOWN_WEAK2_CONTRACT",
    "W2_K_RECENTDOWN5_WEAK2_CONTRACT", "W2_HOLD_RECENTDOWN5_05",
    "W2_INTEGRATED_RECENTDOWN5",
}
YEARS = set(range(2017, 2026))


def build() -> None:
    guards = pd.read_csv(GUARD).fillna("")
    if set(guards.candidate_id) != EXPECTED or len(guards) != len(EXPECTED):
        raise SystemExit("W2 v2 six-cell coverage mismatch")
    if not guards.guard_pass.astype(str).eq("True").all() or not guards.status.eq("COMPLETE").all():
        raise SystemExit("W2 v2 hard guard or completeness failure")
    if not guards.engine_sha_current.astype(str).eq("True").all():
        raise SystemExit("W2 v2 engine fingerprint mismatch")

    summary, annual_rows, activity, g_rows, code_rows, cash_rows = [], [], [], [], [], []
    for row in guards.itertuples(index=False):
        cid = row.candidate_id
        replay = Path(row.replay_root) / "replays" / cid
        annual = pd.read_csv(replay / "yearly_metrics.csv")
        if set(annual.year.astype(int)) != YEARS:
            raise SystemExit(f"W2 v2 missing year: {cid}")
        wealth = float(np.prod(1 + annual.yearly_return))
        strongest = annual.loc[annual.yearly_return.idxmax()]
        summary.append({
            "candidate_id": cid, "wealth_x": wealth,
            "geometric_annual": wealth ** (1 / 9) - 1,
            "worst_annual_mdd": float(annual.mdd.min()),
            "strongest_year": int(strongest.year),
            "strongest_year_return": float(strongest.yearly_return),
            "ex_strongest_year_wealth_x": wealth / (1 + float(strongest.yearly_return)),
            "ex_strongest_year_8yr_geometric": (wealth / (1 + float(strongest.yearly_return))) ** (1 / 8) - 1,
            "max_total_actions": int(annual.maximum_total_actions_per_day.max()),
            "total_actions": int(annual.action_count.sum()),
            "cap_shortfall_sessions": int(annual.cap_shortfall_sessions.sum()),
        })
        for item in annual.itertuples(index=False):
            annual_rows.append({"candidate_id": cid, "year": int(item.year),
                                "yearly_return": float(item.yearly_return),
                                "mdd": float(item.mdd),
                                "transaction_cost_ntd": float(item.transaction_cost_ntd),
                                "action_count": int(item.action_count)})
        for year in sorted(YEARS):
            nav = pd.read_csv(replay / "nav" / f"{year}.csv")
            nav.date = nav.date.astype(str)
            events_path = replay / "events" / f"{year}.csv.gz"
            try:
                events = pd.read_csv(events_path, dtype={"code": str}) if events_path.exists() else pd.DataFrame()
            except pd.errors.EmptyDataError:
                events = pd.DataFrame()
            if not events.empty:
                events.date = events.date.astype(str)
            nav["actual_holding_count"] = holdings_by_day(events, nav)
            nav["g_state"] = nav.g_cap_for_open.map(g_state)
            nav["close_to_close_pnl_ntd"] = nav.nav_close.diff().fillna(nav.nav_close - 1_000_000.0)
            nav["intraday_pnl_ntd"] = nav.nav_close - nav.opening_nav
            nav["overnight_pnl_ntd"] = nav.close_to_close_pnl_ntd - nav.intraday_pnl_ntd
            activity.append({
                "candidate_id": cid, "year": year,
                "g_downgrade_days": int(nav.g_downgrade.sum()),
                "g_recent_downgrade_days": int(nav.g_recent_downgrade.sum()),
                "weak_stock_evidence_days": int(nav.weak_stock_evidence.sum()),
                "joint_recent_downgrade_weak_days": int((
                    nav.g_recent_downgrade & nav.weak_stock_evidence
                    & nav.g_cap_for_open.gt(0) & nav.g_cap_for_open.lt(1)
                ).sum()),
                "slot_expansion_days": int(nav.desired_slot_count.gt(1).sum()),
                "conditional_slot_contractions": int(nav.conditional_slot_contractions.sum()),
                "hold_tightened_days": int(nav.policy_score_drop_ratio.lt(0.1).sum()),
                "max_total_actions": int(nav.maximum_total_actions_count.max()),
                "mean_actual_holdings": float(nav.actual_holding_count.mean()),
                "max_actual_holdings": int(nav.actual_holding_count.max()),
                "days_actual_above_desired_slots": int((nav.actual_holding_count > nav.desired_slot_count).sum()),
                "mean_desired_slots": float(nav.desired_slot_count.mean()),
            })
            cash = reconcile(nav)
            cash_rows.append({"candidate_id": cid, "year": year,
                              "reconciled_max_error_ntd": float(cash.reconciliation_error.max()),
                              "mean_g_required_cash_fraction": float((cash.g_required_cash_reconciled / nav.nav_close).mean()),
                              "mean_opportunity_required_cash_fraction": float((cash.opportunity_required_cash_reconciled / nav.nav_close).mean()),
                              "mean_avoidable_idle_cash_fraction": float((cash.avoidable_idle_cash_reconciled / nav.nav_close).mean())})
            for state, block in nav.groupby("g_state"):
                g_rows.append({"candidate_id": cid, "year": year, "g_state": state,
                               "sessions": len(block),
                               "close_to_close_pnl_ntd": float(block.close_to_close_pnl_ntd.sum()),
                               "intraday_pnl_ntd": float(block.intraday_pnl_ntd.sum()),
                               "overnight_pnl_ntd": float(block.overnight_pnl_ntd.sum()),
                               "mean_actual_holdings": float(block.actual_holding_count.mean()),
                               "mean_desired_slots": float(block.desired_slot_count.mean())})
        codes = pd.read_csv(replay / "code_pnl_attribution.csv.gz", dtype={"code": str})
        for year, block in codes.groupby("year"):
            positive = block.loc[block.captured_price_pnl_ntd.gt(0)]
            if positive.empty:
                continue
            top = positive.sort_values("captured_price_pnl_ntd", ascending=False).iloc[0]
            code_rows.append({"candidate_id": cid, "year": int(year), "top_code": str(top.code).zfill(4),
                              "top_code_share_positive_gross_pnl": float(top.captured_price_pnl_ntd / positive.captured_price_pnl_ntd.sum()),
                              "top_code_gross_pnl_ntd": float(top.captured_price_pnl_ntd),
                              "positive_gross_pnl_ntd": float(positive.captured_price_pnl_ntd.sum())})
    for name, rows in {
        "w2_v2_candidate_summary.csv": summary,
        "w2_v2_annual_returns.csv": annual_rows,
        "w2_v2_policy_activation.csv": activity,
        "w2_v2_g_state_attribution.csv": g_rows,
        "w2_v2_top_code_attribution.csv": code_rows,
        "w2_v2_cash_reconciliation.csv": cash_rows,
    }.items():
        pd.DataFrame(rows).to_csv(ROOT / name, index=False)
    ranked = sorted(summary, key=lambda x: x["wealth_x"], reverse=True)
    (ROOT / "w2_v2_deterministic_ranking.json").write_text(json.dumps({
        "schema_version": 1,
        "status": "EVIDENCE_COMPLETE_PENDING_COST_AND_INDEPENDENT_REVIEW",
        "ranking_primary_kpi": "2017_2025_SAME_CHAIN_TERMINAL_WEALTH_10BPS",
        "ranked_candidate_ids": [row["candidate_id"] for row in ranked],
        "fixed_v4_baseline_not_replaced": True,
        "uses_2026_outcomes": False,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
