"""Reclassify research cash buckets without changing archived economic replays."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def reconcile(nav: pd.DataFrame) -> pd.DataFrame:
    required = {"date", "cash_close", "nav_close", "g_required_cash", "opportunity_required_cash", "avoidable_idle_cash"}
    if missing := required - set(nav):
        raise ValueError(f"cash ledger missing {sorted(missing)}")
    output = nav[["date", "cash_close", "nav_close", "g_required_cash", "opportunity_required_cash"]].copy()
    cash = output.cash_close.clip(lower=0.0)
    if (output.cash_close < -1e-6).any():
        raise ValueError("material negative cash violates no-leverage guard")
    risk = np.minimum(cash, output.g_required_cash.clip(lower=0.0))
    opportunity = np.minimum(cash - risk, output.opportunity_required_cash.clip(lower=0.0))
    avoidable = cash - risk - opportunity
    output["g_required_cash_reconciled"] = risk
    output["opportunity_required_cash_reconciled"] = opportunity
    output["avoidable_idle_cash_reconciled"] = avoidable
    error = (risk + opportunity + avoidable - cash).abs()
    if error.max() > 1e-6 or (avoidable < -1e-6).any():
        raise ValueError("cash classification does not reconcile")
    output["prior_component_minus_cash"] = (
        output.g_required_cash + output.opportunity_required_cash
        + nav.avoidable_idle_cash - output.cash_close
    )
    output["reconciliation_error"] = error
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-root", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--candidates", nargs="+", required=True)
    args = parser.parse_args()
    args.output_root.mkdir(parents=True, exist_ok=True)
    summaries = []
    for candidate in args.candidates:
        replay = args.replay_root / candidate
        nav_files = sorted((replay / "nav").glob("*.csv"))
        if not nav_files:
            raise FileNotFoundError(replay / "nav")
        ledger = pd.concat([reconcile(pd.read_csv(path)).assign(year=int(path.stem)) for path in nav_files], ignore_index=True)
        ledger.insert(0, "candidate_id", candidate)
        ledger.to_csv(args.output_root / f"{candidate}_cash_reconciled.csv.gz", index=False, compression="gzip")
        summaries.append({
            "candidate_id": candidate, "days": len(ledger),
            "prior_mismatch_days_gt_1_ntd": int((ledger.prior_component_minus_cash.abs() > 1).sum()),
            "prior_max_mismatch_ntd": float(ledger.prior_component_minus_cash.abs().max()),
            "reconciled_max_error_ntd": float(ledger.reconciliation_error.max()),
            "mean_g_required_cash_fraction": float((ledger.g_required_cash_reconciled / ledger.nav_close).mean()),
            "mean_opportunity_required_cash_fraction": float((ledger.opportunity_required_cash_reconciled / ledger.nav_close).mean()),
            "mean_avoidable_idle_cash_fraction": float((ledger.avoidable_idle_cash_reconciled / ledger.nav_close).mean()),
        })
    pd.DataFrame(summaries).to_csv(args.output_root / "cash_reconciliation_summary.csv", index=False)


if __name__ == "__main__":
    main()
