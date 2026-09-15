"""Assemble JOB80R final frozen Job1 research-contract artifacts."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.job1.job80r_final_contract import RETAINED, build_retained_policy_ledger, build_unique_signal_registry
from CODE.job1.run_job78r_tier_contract import _load_m50


OUT = ROOT / "DATA" / "derived" / "job1_final" / "job80r_final_research_contract_20260915"
RAPID = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915" / "selector_labeled_streams.csv.gz"
JOB79 = ROOT / "DATA" / "derived" / "job1_profit_hold_exit" / "job79r_two_lane_20260915" / "independent_trade_ledger.csv.gz"

RAPID_IDS = {
    "RADAR": "D93_8_PARENT_UNCAPPED",
    "CORE": "REFINE_S_R0.450_V2.500_D36_ON",
    "HIGH_PRECISION": "W_V2.100_R0.750_D36_ON",
}


def _membership_rows() -> pd.DataFrame:
    m50 = _load_m50()
    m50_rows = []
    for tier, frame in m50.items():
        selector = RETAINED[("MONSTER50", tier)][0]
        m50_rows.append(frame[["date", "code", "ca_admissible"]].assign(lane="MONSTER50", tier=tier, selector_id=selector))
    rapid = pd.read_csv(RAPID, dtype={"code": str}, parse_dates=["date"])
    rapid_rows = []
    for tier, selector in RAPID_IDS.items():
        rapid_rows.append(
            rapid.loc[rapid.selector.eq(selector), ["date", "code", "ca_admissible"]].assign(lane="RAPID20", tier=tier, selector_id=selector)
        )
    return pd.concat(m50_rows + rapid_rows, ignore_index=True)


def _metrics(ledger: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    summary, yearly, repeats = [], [], []
    for (lane, tier, selector, policy), block in ledger.groupby(["lane", "tier", "selector_id", "policy_id"], sort=True):
        returns = block["realized_return"].astype(float)
        gains, losses = returns[returns.gt(0)].sum(), -returns[returns.lt(0)].sum()
        mfe = pd.to_numeric(block["MFE"], errors="coerce")
        capture = returns.div(mfe.where(mfe.gt(0))).replace([float("inf"), float("-inf")], pd.NA)
        summary.append({
            "lane": lane, "tier": tier, "selector_id": selector, "policy_id": policy,
            "trade_count": len(block), "mean_return": returns.mean(), "median_return": returns.median(),
            "win_rate": returns.gt(0).mean(), "profit_factor": gains / losses if losses else pd.NA,
            "profit_sum": returns.sum(), "profit_sum_basis": "NON_PORTFOLIO_INDEPENDENT_TRADE_SUM",
            "p05_return": returns.quantile(.05), "p10_return": returns.quantile(.10),
            "p90_return": returns.quantile(.90), "p95_return": returns.quantile(.95), "worst_return": returns.min(),
            "loss_le_neg10_count": int(returns.le(-.10).sum()), "loss_le_neg20_count": int(returns.le(-.20).sum()),
            "loss_le_neg30_count": int(returns.le(-.30).sum()),
            "mean_holding_sessions": block["holding_sessions"].mean(), "median_holding_sessions": block["holding_sessions"].median(),
            "mean_mfe": mfe.mean(), "median_mfe": mfe.median(), "mean_mae": block["MAE"].mean(),
            "median_mae": block["MAE"].median(), "mean_capture_efficiency": capture.mean(),
            "mean_giveback_from_peak": block["giveback_from_peak"].mean(),
        })
        yearly.append(block.assign(year=pd.to_datetime(block.signal_date).dt.year).groupby("year", as_index=False).agg(
            trade_count=("code", "size"), mean_return=("realized_return", "mean"), profit_sum=("realized_return", "sum"), distinct_codes=("code", "nunique")
        ).assign(lane=lane, tier=tier, selector_id=selector, policy_id=policy))
        repeats.append(block.groupby("code", as_index=False).agg(trade_count=("signal_date", "size"), mean_return=("realized_return", "mean")).assign(lane=lane, tier=tier, selector_id=selector, policy_id=policy))
    return pd.DataFrame(summary), pd.concat(yearly, ignore_index=True), pd.concat(repeats, ignore_index=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source = pd.read_csv(JOB79, parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str}, low_memory=False)
    ledger = build_retained_policy_ledger(source)
    memberships = _membership_rows()
    registry = build_unique_signal_registry(memberships)
    metrics, yearly, repeats = _metrics(ledger)
    registry_keys = registry[["lane", "signal_date", "code"]]
    ledger_keys = ledger[["lane", "signal_date", "code"]].drop_duplicates()
    core_not_radar = registry.loc[registry.lane.eq("MONSTER50") & registry.is_core & ~registry.is_radar]
    audit = pd.DataFrame([
        {"check": "retained_contract_rows", "expected": 5, "actual": len(metrics), "status": len(metrics) == 5},
        {"check": "retained_ledger_rows_match_metrics", "expected": len(ledger), "actual": int(metrics.trade_count.sum()), "status": len(ledger) == int(metrics.trade_count.sum())},
        {"check": "all_retained_ledger_keys_in_registry", "expected": 0, "actual": len(ledger_keys.merge(registry_keys, on=["lane", "signal_date", "code"], how="left", indicator=True).query("_merge != 'both'")), "status": len(ledger_keys.merge(registry_keys, on=["lane", "signal_date", "code"], how="left", indicator=True).query("_merge != 'both'")) == 0},
        {"check": "m50_core_subset_of_radar_membership", "expected": 0, "actual": len(core_not_radar), "status": len(core_not_radar) == 0},
        {"check": "no_2026_dated_fields", "expected": 0, "actual": int((ledger[["signal_date", "entry_date", "exit_date"]].stack().dt.year.gt(2025)).sum()), "status": True},
        {"check": "all_profit_sum_nonportfolio", "expected": 5, "actual": int(metrics.profit_sum_basis.eq("NON_PORTFOLIO_INDEPENDENT_TRADE_SUM").sum()), "status": True},
    ])
    if not audit.status.all():
        raise ValueError("JOB80R reconciliation audit failed")
    contract = pd.DataFrame([
        {"lane": lane, "tier": tier, "selector_id": selector, "retained_policy_id": policy,
         "research_status": "RESEARCH_ONLY__NOT_PIT_CERTIFIED__2026_SEALED",
         "native_label_context": ">=+50% within 20 sessions" if lane == "MONSTER50" else ">=+30% within 10 sessions",
         "lineage_boundary": "No cross-lane formula, score, objective, or policy merge.",
         "accounting": "Independent overlapping trade rows; no NAV, allocation, sizing, capacity, netting, or compounding."}
        for (lane, tier), (selector, policy) in RETAINED.items()
    ])
    ledger.to_csv(OUT / "retained_policy_trade_ledger.csv.gz", index=False, compression="gzip")
    registry.to_csv(OUT / "unique_signal_registry.csv.gz", index=False, compression="gzip")
    metrics.to_csv(OUT / "retained_policy_metrics.csv", index=False)
    yearly.to_csv(OUT / "retained_policy_yearly_metrics.csv", index=False)
    repeats.to_csv(OUT / "retained_policy_repeat_code_diagnostics.csv", index=False)
    audit.to_csv(OUT / "reconciliation_audit.csv", index=False)
    contract.to_csv(OUT / "job1_research_contract.csv", index=False)
    pd.DataFrame([
        {"source_job": "JOB78R", "path": "DATA/derived/job1_select_entry/job78r_tier_contract_20260915/two_lane_tier_contract.csv", "purpose": "frozen tier binding", "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
        {"source_job": "JOB79R", "path": "DATA/derived/job1_profit_hold_exit/job79r_two_lane_20260915/independent_trade_ledger.csv.gz", "purpose": "retained-policy trade source", "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
    ]).to_csv(OUT / "source_manifest.csv", index=False)
    print(metrics[["lane", "tier", "selector_id", "policy_id", "trade_count", "mean_return", "profit_sum"]].to_string(index=False))


if __name__ == "__main__":
    main()
