"""Materialize fixed D7 RCR Recovery events against frozen Job1 signals."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd

def evaluate(d7_path: Path, trades_path: Path, output_dir: Path) -> dict[str, object]:
    d7 = pd.read_csv(d7_path, keep_default_na=False)
    trades = pd.read_csv(trades_path, low_memory=False)
    d7["date"] = pd.to_datetime(d7["date"], errors="raise")
    trades["signal_date"] = pd.to_datetime(trades["signal_date"], errors="raise")
    if trades.signal_date.dt.year.gt(2025).any(): raise ValueError("2026 strategy outcomes are sealed")
    events = d7[d7.recovery_confirmed.astype(str).str.lower().eq("true")].copy()
    events["available_at"] = events["date"].dt.strftime("%Y-%m-%d") + "_AFTER_CLOSE_FOR_T_PLUS_1"
    matched = trades.merge(events[["date","rcr","crash_pressure","recovery_pressure","available_at"]], left_on="signal_date", right_on="date", how="inner", validate="many_to_many")
    output_dir.mkdir(parents=True, exist_ok=True)
    events.to_csv(output_dir / "rcr_confirmed_events.csv", index=False)
    matched.to_csv(output_dir / "rcr_confirmed_same_signal_trades.csv.gz", index=False, compression="gzip")
    yearly = matched.assign(year=matched.signal_date.dt.year).groupby("year",as_index=False).agg(event_matched_trades=("realized_return","size"),mean_realized_return=("realized_return","mean"),profit_sum=("realized_return","sum"))
    yearly.to_csv(output_dir / "rcr_confirmed_yearly_signal_diagnostics.csv", index=False)
    result={"basis":"D7_RCR_FIXED_CONFIRMATION_EVENT__T_CLOSE_TO_T_PLUS_1__FROZEN_JOB1_SIGNAL_DIAGNOSTIC__NOT_REENTRY_RULE_OR_PORTFOLIO_NAV","uses_2026_outcomes":False,"confirmed_event_count":len(events),"same_signal_frozen_trade_count":len(matched),"event_year_counts":events.date.dt.year.value_counts().sort_index().to_dict()}
    (output_dir/"recovery_event_summary.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    return result

if __name__ == "__main__":
    p=argparse.ArgumentParser();p.add_argument("--d7",type=Path,required=True);p.add_argument("--trades",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args();print(json.dumps(evaluate(a.d7,a.trades,a.output_dir),indent=2))
