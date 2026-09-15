"""Repair a pre-fix JOB79R M50 grid label materialization."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.job1.job79r_profit_hold_exit import M50_POLICIES, restore_m50_policy_ids
from CODE.job1.run_job79r_profit_hold_exit import OUT, _metrics


def main() -> None:
    path = OUT / "independent_trade_ledger.csv.gz"
    ledger = pd.read_csv(path, parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str}, low_memory=False)
    m50 = ledger.lane.eq("MONSTER50")
    if not set(ledger.loc[m50, "policy_id"]).issubset(set(M50_POLICIES) | {"M50_GRID"}):
        raise ValueError("repair encountered an unknown M50 policy id")
    ledger.loc[m50] = restore_m50_policy_ids(ledger.loc[m50])
    actual = set(ledger.loc[m50, "policy_id"])
    if actual != set(M50_POLICIES):
        raise ValueError(f"restored M50 policy coverage mismatch: {sorted(actual)}")
    ledger.to_csv(path, index=False, compression="gzip")
    metrics, tails, yearly, repeat = [], [], [], []
    for (lane, tier, policy), block in ledger.groupby(["lane", "tier", "policy_id"], sort=True):
        summary, one_tail, one_yearly, one_repeat = _metrics(block, lane, tier, policy)
        metrics.append(summary); tails.append(one_tail); yearly.append(one_yearly); repeat.append(one_repeat)
    pd.DataFrame(metrics).to_csv(OUT / "trade_metrics.csv", index=False)
    pd.concat(tails, ignore_index=True).to_csv(OUT / "return_tails.csv", index=False)
    pd.concat(yearly, ignore_index=True).to_csv(OUT / "yearly_trade_metrics.csv", index=False)
    pd.concat(repeat, ignore_index=True).to_csv(OUT / "repeat_code_diagnostic.csv", index=False)


if __name__ == "__main__":
    main()
