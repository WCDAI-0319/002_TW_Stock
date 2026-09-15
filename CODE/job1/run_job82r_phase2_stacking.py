"""Bounded causal-stack replay over frozen JOB80 memberships; research-only."""
from __future__ import annotations
from pathlib import Path
import sys
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from CODE.job1.job82r_rapid_stacking import causal_stack_links
from CODE.job1.run_job78r_tier_contract import _load_m50
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv

RUN_ONE=Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
RAPID=ROOT/'DATA/derived/rapid20_job1/job77r_select_entry_20260915'
OUT=ROOT/'DATA/derived/job1_alpha_research/job82r_rapid_denominator_stacking_20260916'
PAIRS=[('M50_RADAR_X_RAPID_RADAR','RADAR','RADAR'),('M50_RADAR_X_RAPID_CORE','RADAR','CORE'),('M50_RADAR_X_RAPID_HIGH_PRECISION','RADAR','HIGH_PRECISION'),('M50_CORE_X_RAPID_RADAR','CORE','RADAR'),('M50_CORE_X_RAPID_CORE','CORE','CORE'),('M50_CORE_X_RAPID_HIGH_PRECISION','CORE','HIGH_PRECISION')]
RID={'RADAR':'D93_8_PARENT_UNCAPPED','CORE':'REFINE_S_R0.450_V2.500_D36_ON','HIGH_PRECISION':'REFINE_W_V2.100_R0.750_D36_ON'}

def _year(y):
 a=RUN_ONE/('01_Raw_Market_2017_2021.zip' if y<=2021 else '02_Raw_Market_2022_2025.zip')
 return load_nested_yearly_market_csv(a,y)
def _sessions():
 s=pd.DatetimeIndex([])
 for y in range(2017,2026): s=s.union(pd.DatetimeIndex(pd.read_csv(RAPID/'yearly'/f'sessions_{y}.csv')['date']))
 return s
def _outcomes(keys):
 market=pd.concat([_year(y) for y in range(2017,2026)],ignore_index=True)
 market['date']=pd.to_datetime(market.date); market['code']=market.code.astype(str).str.zfill(4); market=market.sort_values(['code','date'])
 wanted={(pd.Timestamp(d),str(c).zfill(4)) for d,c in keys[['stack_signal_date','code']].itertuples(index=False,name=None)}
 records=[]
 for code, frame in market.groupby('code',sort=False):
  dates=frame.date.tolist(); pos={d:i for i,d in enumerate(dates)}
  for d,c in [x for x in wanted if x[1]==code]:
   i=pos.get(d)
   if i is None or i+1>=len(frame): continue
   entry=float(frame.iloc[i+1].open); rec={'stack_signal_date':d,'code':code,'stack_entry_date':frame.iloc[i+1].date,'entry_open':entry}
   for h,name in ((10,'rapid'),(20,'m50')):
    if i+h<len(frame) and entry>0:
     high=pd.to_numeric(frame.iloc[i+1:i+h+1].high,errors='coerce').max()
     rec[f'{name}_evaluable']=pd.notna(high); rec[f'stack_{name}_positive']=bool(high>=entry*(1.30 if name=='rapid' else 1.50)) if pd.notna(high) else pd.NA
    else: rec[f'{name}_evaluable']=False; rec[f'stack_{name}_positive']=pd.NA
   records.append(rec)
 return pd.DataFrame(records)
def main():
 OUT.mkdir(parents=True,exist_ok=True); m50={k:v.loc[v.ca_admissible].copy() for k,v in _load_m50().items()}
 streams=pd.read_csv(RAPID/'selector_labeled_streams.csv.gz',dtype={'code':str},parse_dates=['date']); rapid={k:streams.loc[streams.selector.eq(v)&streams.ca_admissible,['date','code','positive']].copy() for k,v in RID.items()}
 grid=[]; links=[]; cal=_sessions()
 for name,mt,rt in PAIRS:
  configs=[('SAME_DAY_CONFIRMATION',0),('M50_ANCHORED_RAPID_RECENT',1),('M50_ANCHORED_RAPID_RECENT',3),('RAPID_ANCHORED_M50_RECENT',1),('RAPID_ANCHORED_M50_RECENT',3),('PAIR_COMPLETION',1),('PAIR_COMPLETION',3)]
  for family,w in configs:
   cid=f'{name}__{family}__W{w}'; grid.append({'configuration_id':cid,'tier_pair':name,'m50_tier':mt,'rapid_tier':rt,'family':family,'window_sessions':w,'predeclared':True})
   x=causal_stack_links(m50[mt],rapid[rt],cal,family=family,window_sessions=w)
   links.append(x.assign(configuration_id=cid,tier_pair=name,m50_tier=mt,rapid_tier=rt,family=family,window_sessions=w))
 grid=pd.DataFrame(grid); raw=pd.concat(links,ignore_index=True); outcomes=_outcomes(raw[['stack_signal_date','code']].drop_duplicates())
 ledger=raw.merge(outcomes,on=['stack_signal_date','code'],how='left',validate='many_to_one')
 ledger.to_csv(OUT/'stacking_candidate_ledger.csv.gz',index=False,compression='gzip'); grid.to_csv(OUT/'stacking_configuration_grid_pre_outcome.csv',index=False)
 rows=[]; yearly=[]
 for c,x in ledger.groupby('configuration_id',sort=True):
  for label,evalcol in (('M50_NATIVE','m50_evaluable'),('RAPID_NATIVE','rapid_evaluable')):
   z=x.loc[x[evalcol].fillna(False)].copy(); p=f'stack_{label.split("_")[0].lower()}_positive'; n=len(z); hit=int(z[p].fillna(False).sum()) if n else 0
   rows.append({'configuration_id':c,'native_outcome':label,'candidate_count':len(x),'evaluable_count':n,'positive_count':hit,'precision':hit/n if n else float('nan'),'unique_codes':z.code.nunique(),'supported_years':z.stack_signal_date.dt.year.nunique(),'mean_session_gap':x.session_gap.mean(),'anchor_lanes':'|'.join(sorted(x.anchor_lane.unique()))})
   for y,g in z.groupby(z.stack_signal_date.dt.year): yearly.append({'configuration_id':c,'native_outcome':label,'year':int(y),'count':len(g),'positives':int(g[p].fillna(False).sum()),'precision':g[p].fillna(False).mean()})
 pd.DataFrame(rows).to_csv(OUT/'stacking_alpha_metrics.csv',index=False); pd.DataFrame(yearly).to_csv(OUT/'stacking_yearly_stability.csv',index=False)
 conc=ledger.groupby(['configuration_id','code'],as_index=False).size().rename(columns={'size':'candidate_count'}); conc.to_csv(OUT/'stacking_overlap_concentration.csv',index=False)
 pd.DataFrame([{'scope':'STACK_ENTRY_RESEARCH_LABELS_ONLY','status':'NOT_POLICY_REPLAYED','reason':'JOB82R preserves frozen exit policies; no new exit recomputation was used for stack selection'}]).to_csv(OUT/'stacking_trade_context.csv',index=False)
 print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__': main()
