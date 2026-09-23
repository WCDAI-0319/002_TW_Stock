"""R4 current bounded analogue of D69 repeated weak-entry permission."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd
from CODE.research.build_job3_i_revenue_inventory import attach_latest_revenue

KEY=['lane','tier','selector_id','signal_date','code','entry_date','exit_date']

def build(base: pd.DataFrame, events: pd.DataFrame, panel: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame]:
    for x in (base,events):
        for c in ('signal_date','entry_date','exit_date'): x[c]=pd.to_datetime(x[c])
        x['code']=x.code.astype(str).str.zfill(4)
    tagged=base.merge(events[KEY+['ignition_type']],on=KEY,how='left',validate='one_to_one')
    # D69's cap is prior same-code/lane entries in a 10-session window, not
    # the diagnostic ledger's lifetime repeat ordinal.
    tagged['_prior_same_lane_10'] = 0
    for _, group in tagged.sort_values(['code','lane','entry_date','signal_date']).groupby(['code','lane'], sort=False):
        prior=[]
        for row in group.itertuples():
            prior=[value for value in prior if value >= row.entry_date - pd.Timedelta(days=14)]
            tagged.loc[row.Index, '_prior_same_lane_10'] = len(prior)
            prior.append(row.entry_date)
    tagged=attach_latest_revenue(tagged,panel)
    confirmed=tagged.positive_yoy.fillna(False).astype(bool)&tagged.accelerating_yoy.fillna(False).astype(bool)
    block=(tagged.lane.eq('MONSTER50')&tagged.tier.eq('RADAR')&tagged.ignition_type.eq('REPEAT_SAME_LANE_IGNITION')&tagged._prior_same_lane_10.ge(3)&~confirmed)
    audit=tagged.loc[block,KEY+['_prior_same_lane_10','revenue_available_at']].copy()
    return tagged.loc[~block,base.columns].copy(),audit

def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--events',type=Path,required=True);p.add_argument('--panel',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);a=p.parse_args()
 base=pd.read_csv(a.base,low_memory=False); events=pd.read_csv(a.events,low_memory=False); panel=pd.read_csv(a.panel,parse_dates=['available_at'],low_memory=False)
 out,audit=build(base,events,panel)
 if pd.to_datetime(out.signal_date).max()>pd.Timestamp('2025-12-31'):raise ValueError('sealed 2026 output')
 a.output.parent.mkdir(parents=True,exist_ok=True);out.to_csv(a.output,index=False,compression='gzip');audit.to_csv(a.audit,index=False)
 print(json.dumps({'blocked':len(audit),'years':audit.signal_date.dt.year.value_counts().sort_index().to_dict(),'uses_2026_outcomes':False}))
if __name__=='__main__':main()
