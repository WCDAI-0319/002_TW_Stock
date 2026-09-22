"""Cheap problem-year screen for year-agnostic I x native-tier allocation."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
from CODE.research.optimize_job2_block_e_allocation import allocate_daily_cohorts, yearly_reset_daily_cohort_proxy

def score(rows: pd.DataFrame, mode: str) -> pd.DataFrame:
    out=rows.copy(); tier=out.tier_identity.map({"RAPID20_HIGH_PRECISION":1.25,"RAPID20_CORE":1.0,"MONSTER50_CORE":1.0,"RAPID20_RADAR":0.75,"MONSTER50_RADAR":0.75})
    info=pd.Series(1.0,index=out.index); info.loc[out.i_revenue_confirmed]=1.25; info.loc[out.i_revenue_available & ~out.i_revenue_confirmed]=0.75
    out["m_score"]={"I_ONLY":info,"TIER_ONLY":tier,"I_X_TIER":info*tier}[mode]
    return allocate_daily_cohorts(out)
def main()->None:
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    rows=pd.read_csv(a.input,parse_dates=["signal_date"],low_memory=False); results=[]
    for mode in ("I_ONLY","TIER_ONLY","I_X_TIER"):
        annual,_=yearly_reset_daily_cohort_proxy(score(rows,mode)); annual["mode"]=mode; results.append(annual)
    a.output.parent.mkdir(parents=True,exist_ok=True);pd.concat(results).to_csv(a.output,index=False)
if __name__=="__main__":main()
