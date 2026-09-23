"""Build the R1 targeted Rapid restoration carrier with frozen D46 semantics."""
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd

from CODE.rapid20.d46_proxy_replay import replay_d46_candidate
from CODE.research.build_job2_block_g_liquidity_candidates import has_continuous_observability
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.optimize_job2_block_e_allocation import add_strict_closed_loss_memory, allocate_daily_cohorts, attach_g_cap, tier_identity
from CODE.research.optimize_job2_block_f_sizing import apply_position_cap
from CODE.research.screen_job3_run1_r1_targeted_coverage import RESTORED_SELECTOR


def _archive(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def required_market_years_for_r1() -> tuple[int, int, int]:
    """Include the following year so late-2019 D46 identities can close deterministically."""
    return (2018, 2019, 2020)


def build(base: pd.DataFrame, frontier: pd.DataFrame, market: pd.DataFrame, g: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    base = base.copy()
    for col in ("signal_date", "entry_date", "exit_date"):
        base[col] = pd.to_datetime(base[col])
    base["code"] = base.code.astype(str).str.zfill(4)
    frontier["date"] = pd.to_datetime(frontier.date)
    frontier["code"] = frontier.code.astype(str).str.zfill(4)
    restored = frontier.loc[(frontier.selector == RESTORED_SELECTOR) & frontier.date.dt.year.eq(2019), ["date", "code"]].drop_duplicates()
    existing = base.loc[base.lane.eq("RAPID20"), ["signal_date", "code"]].drop_duplicates()
    extra = restored.rename(columns={"date": "signal_date"}).merge(existing, on=["signal_date", "code"], how="left", indicator=True)
    extra = extra.loc[extra._merge.eq("left_only"), ["signal_date", "code"]]
    entries = extra.rename(columns={"signal_date": "date"}).assign(entry_tier="CORE")
    replay = replay_d46_candidate(entries, market, "D46-MAX-T40-20BD")
    if replay.empty:
        raise ValueError("R1 restoration produced no D46 executable identities")
    new = pd.DataFrame(columns=base.columns, index=range(len(replay)))
    new["lane"] = "RAPID20"; new["tier"] = "CORE"; new["selector_id"] = RESTORED_SELECTOR
    new["signal_date"] = pd.to_datetime(replay.signal_date); new["code"] = replay.code
    for col in ("entry_date", "entry_price", "exit_date", "exit_price", "exit_reason", "realized_return"):
        new[col] = replay[col]
    new["holding_sessions"] = replay.holding_bd
    new["policy_id"] = "D46-MAX-T40-20BD"; new["source_job"] = "JOB3_R1_D56_TARGETED_RECONSTRUCTION"
    new["provenance_pointer"] = "DATA/derived/job3_third_revision/r1_targeted_rapid_coverage_2019.json"
    new["decision_date"] = new.signal_date; new["m_score"] = 1.0
    combined = pd.concat([base, new], ignore_index=True)
    combined = combined.drop(columns=[c for c in ("current_cap", "g_state") if c in combined], errors="ignore")
    combined = attach_g_cap(combined, g); combined["tier_identity"] = tier_identity(combined)
    combined = allocate_daily_cohorts(combined); combined = apply_position_cap(combined, max_position_share=1.0); combined = add_strict_closed_loss_memory(combined)
    combined["allocation_candidate_id"] = "EQUAL_SCORE_BASELINE"; combined["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    return combined, len(new)


def apply_restored_liquidity_policy(rows: pd.DataFrame, *, skip_liquidity_filter: bool) -> pd.DataFrame:
    """Keep the reconstructed identities intact when an external availability sweep follows."""
    if skip_liquidity_filter:
        return rows.copy()
    restored = rows.source_job.eq("JOB3_R1_D56_TARGETED_RECONSTRUCTION")
    return rows.loc[~restored | rows.eligible_obs_10d.fillna(False).astype(bool)].copy()


def main() -> None:
    p=argparse.ArgumentParser(); p.add_argument('--base',type=Path,required=True); p.add_argument('--frontier',type=Path,required=True); p.add_argument('--g-ledger',type=Path,required=True); p.add_argument('--source',type=Path,required=True); p.add_argument('--output',type=Path,required=True); p.add_argument('--skip-liquidity-filter',action='store_true'); a=p.parse_args()
    base=pd.read_csv(a.base,low_memory=False); frontier=pd.read_csv(a.frontier,low_memory=False); market=pd.concat([load_nested_yearly_market_csv(_archive(a.source,y),y) for y in required_market_years_for_r1()],ignore_index=True); market['date']=pd.to_datetime(market.date); market['code']=market.code.astype(str).str.zfill(4)
    output,n=build(base,frontier,market,pd.read_csv(a.g_ledger,parse_dates=['decision_date']))
    # Apply the frozen OBS10 rule only to newly restored rows; incumbent rows are already eligible.
    sessions=pd.DatetimeIndex(sorted(market.date.unique())); observed={c:pd.DatetimeIndex(sorted(x.date.unique())) for c,x in market.groupby('code')}
    extra=output.source_job.eq('JOB3_R1_D56_TARGETED_RECONSTRUCTION')
    output.loc[extra,'eligible_obs_10d']=[has_continuous_observability(observed.get(c,pd.DatetimeIndex([])),sessions,d,10) for c,d in output.loc[extra,['code','signal_date']].itertuples(index=False)]
    output=apply_restored_liquidity_policy(output, skip_liquidity_filter=a.skip_liquidity_filter)
    if output[['signal_date','entry_date','exit_date']].stack().max()>pd.Timestamp('2025-12-31'): raise ValueError('sealed 2026 output')
    a.output.parent.mkdir(parents=True,exist_ok=True); output.to_csv(a.output,index=False,compression='gzip'); print({'restored_d46_identities':n,'obs10_retained':int((output.source_job=='JOB3_R1_D56_TARGETED_RECONSTRUCTION').sum())})

if __name__=='__main__': main()
