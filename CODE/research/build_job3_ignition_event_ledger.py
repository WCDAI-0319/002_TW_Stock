"""Decision-time repeat and cross-lane ignition event ledger."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

def build(rows: pd.DataFrame)->pd.DataFrame:
    x=rows.copy(); x['code']=x.code.astype(str).str.zfill(4); x['signal_date']=pd.to_datetime(x.signal_date); x['entry_date']=pd.to_datetime(x.entry_date); x['exit_date']=pd.to_datetime(x.exit_date)
    events=pd.Series(index=x.index,dtype='object')
    for _,g in x.sort_values(['code','entry_date','signal_date']).groupby('code',sort=False):
        active=[]
        repeat_number=0
        for r in g.itertuples():
            active=[p for p in active if p.exit_date>=r.entry_date]
            same=any(p.lane==r.lane for p in active); cross=any(p.lane!=r.lane for p in active)
            kind='CROSS_LANE_IGNITION' if cross else ('REPEAT_SAME_LANE_IGNITION' if same else 'FIRST_IGNITION')
            events.loc[r.Index]=kind
            if kind=='REPEAT_SAME_LANE_IGNITION': repeat_number+=1
            x.loc[r.Index,'repeat_ignition_number']=repeat_number
            active.append(r)
    x['ignition_type']=events; return x
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args(); x=pd.read_csv(a.input,low_memory=False); y=build(x); a.output.parent.mkdir(parents=True,exist_ok=True);y.to_csv(a.output,index=False,compression='gzip')
if __name__=='__main__':main()
