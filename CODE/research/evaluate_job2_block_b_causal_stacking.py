"""Block-B causal M50-anchor stacking evidence over frozen Job1 trades."""
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd


def causal_m50_anchor_overlay(stacks: pd.DataFrame, trades: pd.DataFrame, *, m50_tier: str) -> pd.DataFrame:
    """Join a pre-outcome M50 anchor to its unchanged frozen Job1 trade only."""
    required_stack = {"code", "m50_signal_date", "stack_signal_date", "configuration_id"}
    required_trade = {"code", "signal_date", "lane", "tier", "realized_return"}
    if missing := required_stack - set(stacks.columns): raise ValueError(f"stack ledger missing {sorted(missing)}")
    if missing := required_trade - set(trades.columns): raise ValueError(f"trade ledger missing {sorted(missing)}")
    left = stacks.copy(); right = trades.copy()
    for frame, col in ((left, "m50_signal_date"), (left, "stack_signal_date"), (right, "signal_date")):
        frame[col] = pd.to_datetime(frame[col], errors="raise").dt.normalize()
    left["code"] = left["code"].astype(str).str.zfill(4); right["code"] = right["code"].astype(str).str.zfill(4)
    left = left[left["stack_signal_date"].ge(left["m50_signal_date"])].copy()
    right = right[right["lane"].eq("MONSTER50") & right["tier"].eq(m50_tier)].copy()
    return left.merge(right, left_on=["code", "m50_signal_date"], right_on=["code", "signal_date"], how="inner", validate="many_to_one")


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--stacks",type=Path,required=True); p.add_argument("--trades",type=Path,required=True); p.add_argument("--output-dir",type=Path,required=True); args=p.parse_args()
    stacks=pd.read_csv(args.stacks,dtype={"code":str}); trades=pd.read_csv(args.trades,dtype={"code":str},low_memory=False)
    config="M50_RADAR_X_RAPID_HIGH_PRECISION__M50_ANCHORED_RAPID_RECENT__W3"
    source=stacks[stacks["configuration_id"].eq(config)].copy()
    overlay=causal_m50_anchor_overlay(source,trades,m50_tier="RADAR")
    overlay["year"]=overlay["signal_date"].dt.year
    yearly=overlay.groupby("year",as_index=False).agg(trade_count=("code","size"),profit_sum=("realized_return","sum"),mean_return=("realized_return","mean"),unique_codes=("code","nunique"))
    summary=pd.DataFrame([{"configuration_id":config,"anchor":"M50_RADAR","causal_stack_candidates":len(source),"matched_frozen_trades":len(overlay),"profit_sum":overlay.realized_return.sum(),"mean_return":overlay.realized_return.mean(),"years":overlay.year.nunique(),"basis":"FROZEN_JOB1_M50_TRADES__PRE_OUTCOME_CAUSAL_STACK_OVERLAY__NOT_PORTFOLIO_NAV"}])
    args.output_dir.mkdir(parents=True,exist_ok=True); overlay.to_csv(args.output_dir/'causal_m50_anchor_trade_overlay.csv.gz',index=False,compression='gzip'); yearly.to_csv(args.output_dir/'causal_m50_anchor_yearly.csv',index=False); summary.to_csv(args.output_dir/'block_b_summary.csv',index=False); print(summary.to_string(index=False))
if __name__=='__main__': main()
