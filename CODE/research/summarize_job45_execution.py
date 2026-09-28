"""Compact deterministic guard screen for Job4.5 research-only replays."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path("DATA/derived/job45_execution_20260929")
ENGINE = Path("CODE/research/run_job4_target_weight_portfolio.py")
RUNNER = Path("CODE/research/run_job45_execution.py")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    liquidity = pd.read_csv(ROOT / "liquidity_participation_audit.csv")
    rows = []
    for directory in sorted((ROOT / "replays").iterdir()):
        annual_path = directory / "yearly_metrics.csv"
        pin_path = directory / "candidate_input_fingerprint.json"
        if not (annual_path.is_file() and pin_path.is_file()):
            continue
        annual = pd.read_csv(annual_path)
        annual = annual.loc[annual.year.between(2018, 2025)].sort_values("year")
        if annual.year.tolist() != list(range(2018, 2026)):
            raise ValueError(f"INCOMPLETE_YEARLY_COHORT {directory.name}")
        if not np.isfinite(annual.yearly_return.to_numpy()).all():
            raise ValueError(f"NONFINITE_RETURN {directory.name}")
        pin = json.loads(pin_path.read_text(encoding="utf-8"))
        observed = liquidity.loc[liquidity.candidate_id.eq(directory.name)]
        if observed.year.tolist() != list(range(2018, 2026)):
            raise ValueError(f"INCOMPLETE_LIQUIDITY_COHORT {directory.name}")
        cap_fail = int(annual.cap_shortfall_sessions.sum())
        volume_excess = int(observed.actions_over_100pct_daily_volume.sum())
        volume_missing = int(observed.market_volume_rows_missing_or_zero.sum())
        gross_recon_max = float(annual.gross_code_pnl_reconciliation_ntd.abs().max())
        rows.append({
            "candidate_id": directory.name,
            "geo_2018_2025": float(np.prod(1 + annual.yearly_return) ** (1 / 8) - 1),
            "worst_annual_return": float(annual.yearly_return.min()),
            "worst_annual_mdd": float(annual.mdd.min()),
            "mean_annual_actions": float(annual.action_count.mean()),
            "mean_annual_turnover_ntd": float(annual.turnover_notional.mean()),
            "mean_tracking_error": float(annual.mean_target_tracking_error.mean()),
            "total_assumed_cost_ntd": float(annual.transaction_cost_ntd.sum()),
            "max_g_cap_shortfall_ntd": float(annual.maximum_cap_shortfall.max()),
            "g_cap_shortfall_sessions": cap_fail,
            "max_gross_code_pnl_reconciliation_ntd": gross_recon_max,
            "market_volume_missing_or_zero_orders": volume_missing,
            "orders_over_full_session_proxy_volume": volume_excess,
            "max_full_session_proxy_participation": float(observed.volume_participation_max.max()),
            "fixed_target_pin": pin["source_candidate_pin_sha256"],
            "engine_pin": pin["engine_sha256"],
            "runner_pin": pin["runner_sha256"],
            "current_source_hash_match": pin["engine_sha256"] == sha256(ENGINE)
            and pin["runner_sha256"] == sha256(RUNNER),
            "g_and_accounting_guard_pass": cap_fail == 0 and gross_recon_max <= 1e-5,
            "proxy_liquidity_screen_pass": volume_missing == 0 and volume_excess == 0,
            "source_maturity": "PIT_PROXY_RESEARCH_ONLY",
            "cost_maturity": "UNCALIBRATED_10BPS_SENSITIVITY",
        })
    result = pd.DataFrame(rows)
    result.to_csv(ROOT / "deterministic_guard_matrix.csv", index=False)


if __name__ == "__main__":
    main()
