"""Fail-closed disposition and guard summary for new DSM replay directories."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ENGINE = Path("CODE/research/run_job4_target_weight_portfolio.py")
FIXED_V4 = "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(root: Path, expected_engine_sha: str | None = None,
          expected_cost_bps: float = 10.0) -> list[dict[str, object]]:
    engine_pin = expected_engine_sha or sha(ENGINE)
    rows = []
    for path in sorted((root / "replays").glob("*")):
        if not path.is_dir():
            continue
        fingerprint = path / "candidate_input_fingerprint.json"
        if not fingerprint.exists():
            continue
        identity = json.loads(fingerprint.read_text(encoding="utf-8"))
        annual_path = path / "yearly_metrics.csv"
        rejected_path = path / "feasibility_rejection.json"
        row: dict[str, object] = {
            "candidate_id": path.name,
            "replay_root": root.as_posix(),
            "engine_sha_current": identity.get("engine_sha256") == engine_pin,
            "source_pin_present": bool(identity.get("source_candidate_pin_sha256")),
            "fixed_v4_candidate": identity.get("fixed_target_candidate_id"),
            "uses_2026_outcomes": bool(identity.get("uses_2026_outcomes")),
            "cost_bps": identity.get("transaction_cost_bps"),
            "strict_total_action_budget": identity.get("strict_total_action_budget"),
        }
        if annual_path.exists():
            annual = pd.read_csv(annual_path)
            years = set(annual.year.astype(int))
            wealth = float(np.prod(1.0 + annual.yearly_return))
            nav_files = sorted((path / "nav").glob("*.csv"))
            minimum_cash = min(
                (float(pd.read_csv(nav, usecols=["cash_close"]).cash_close.min()) for nav in nav_files),
                default=float("nan"),
            )
            row.update({
                "status": "COMPLETE" if years == set(range(2017, 2026)) else "INCOMPLETE",
                "year_count": len(years),
                "wealth_x": wealth,
                "geometric_annual": wealth ** (1 / 9) - 1 if wealth > 0 else None,
                "worst_annual_mdd": float(annual.mdd.min()),
                "max_total_actions": int(annual.maximum_total_actions_per_day.max()),
                "cap_shortfall_sessions": int(annual.cap_shortfall_sessions.sum()),
                "all_open_caps_pass": bool(annual.all_open_cap_invariants_pass.all()),
                "max_gross_code_pnl_reconciliation_abs_ntd": float(annual.gross_code_pnl_reconciliation_ntd.abs().max()),
                "max_net_code_pnl_reconciliation_abs_ntd": float((
                    annual.reconstructed_code_pnl_sum_ntd - annual.transaction_cost_ntd
                    - annual.portfolio_pnl_ntd
                ).abs().max()),
                "minimum_cash_close_ntd": minimum_cash,
                "guard_pass": bool(
                    years == set(range(2017, 2026))
                    and annual.maximum_total_actions_per_day.max() <= 10
                    and annual.cap_shortfall_sessions.sum() == 0
                    and annual.all_open_cap_invariants_pass.all()
                    and annual.gross_code_pnl_reconciliation_ntd.abs().max() < 1e-5
                    and (annual.reconstructed_code_pnl_sum_ntd - annual.transaction_cost_ntd
                         - annual.portfolio_pnl_ntd).abs().max() < 1e-5
                    and len(nav_files) == 9
                    and minimum_cash >= -1e-6
                    and identity.get("uses_2026_outcomes") is False
                    and identity.get("engine_sha256") == engine_pin
                    and identity.get("fixed_target_candidate_id") == FIXED_V4
                    and bool(identity.get("source_candidate_pin_sha256"))
                    and identity.get("transaction_cost_bps") == expected_cost_bps
                    and identity.get("strict_total_action_budget") == 10
                ),
            })
        elif rejected_path.exists():
            rejected = json.loads(rejected_path.read_text(encoding="utf-8"))
            row.update({"status": rejected.get("status"), "rejection_reason": rejected.get("reason"),
                        "guard_pass": False})
        else:
            row.update({"status": "RUNNING_OR_PARTIAL", "guard_pass": False})
        rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-roots", nargs="+", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-engine-sha", help="Historical pinned engine SHA, when later task work changes the engine")
    parser.add_argument("--expected-cost-bps", type=float, default=10.0)
    args = parser.parse_args()
    rows = [row for root in args.replay_roots for row in audit(root, args.expected_engine_sha,
                                                            args.expected_cost_bps)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
