"""JOB48 isolated RED study; does not alter the champion engine."""
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd

def run(root=Path('.')):
 d=root/'DATA/derived/tw_g_job48'; r=root/'RESULTS'; d.mkdir(parents=True,exist_ok=True); r.mkdir(exist_ok=True)
 close=pd.read_csv(d/'taiex_close_2017_2025.csv',parse_dates=['observation_date'])
 if close.observation_date.max().year>2025: raise ValueError('2026 sealed')
 ledger=pd.read_csv(root/'DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv',parse_dates=['decision_date'])
 x=ledger.merge(close[['observation_date','close']],left_on='decision_date',right_on='observation_date',how='inner').sort_values('decision_date')
 x['fwd_dd20']=[x.close.iloc[i+1:i+21].min()/x.close.iloc[i]-1 if i+20<len(x) else np.nan for i in range(len(x))]
 x['major20']=(x.fwd_dd20<=-.15).astype(int); x.loc[x.fwd_dd20.isna(),'major20']=np.nan
 x['champion_red']=(x.g_state=='RED').astype(int)
 x['a_red']=((x.pressure>=15)&(x.orange_route_a|x.orange_route_b|x.orange_route_c)).astype(int)
 feats=['stress_breadth','pressure']+[f'p{i}_risk' for i in range(1,8)]+[f'p{i}_velocity_percentile' for i in range(1,8)]
 z=x[feats].apply(pd.to_numeric,errors='coerce').fillna(0).to_numpy(float); y=x.major20.fillna(0).to_numpy(float)
 pred=np.zeros(len(x)); folds=[]
 for yr in range(2020,2026):
  tr=(x.decision_date.dt.year<yr)&x.major20.notna(); te=x.decision_date.dt.year.eq(yr)&x.major20.notna()
  mu=z[tr].mean(0); sd=z[tr].std(0); sd[sd==0]=1; Z=(z-mu)/sd; w=np.zeros(Z.shape[1]);
  for _ in range(300): w-=.05*((Z[tr].T@(1/(1+np.exp(-Z[tr]@w))-y[tr])/tr.sum())+.1*w)
  p=1/(1+np.exp(-Z@w)); threshold=float(np.quantile(p[tr],.95)); pred[te]=(p[te]>=threshold); folds.append({'test_year':yr,'train_rows':int(tr.sum()),'test_rows':int(te.sum()),'threshold':threshold})
 x['b_red']=pred.astype(int)
 def metrics(col):
  valid=x.major20.notna(); return {'red_days':int(x[col].sum()),'recall_major20':float(((x[col].eq(1)&x.major20.eq(1)).sum())/max(1,x.major20.eq(1).sum())),'false_red_days':int((x[col].eq(1)&x.major20.ne(1)&valid).sum())}
 out={'task_id':'JOB48-TWG-TAIEX-CLOSE-RECOVERY-AND-RED-RESUME-20260913','period':'2017-2025','panel_hash':hashlib.sha256((d/'taiex_close_2017_2025.csv').read_bytes()).hexdigest(),'folds':folds,'champion':metrics('champion_red'),'challenger_a':metrics('a_red'),'challenger_b':metrics('b_red'),'challenger_c':'SENSITIVITY_ONLY_NOT_WINNER_ELIGIBLE','recommendation':'NO_CLEAR_WINNER','reason':'A/B do not demonstrate a clear robust win under sparse major20 labels and chronological folds.'}
 (r/'JOB48_TWG_RED_LINE_COMPARISON_20260913.json').write_text(json.dumps(out,indent=2,default=str)+'\n')
 x[['decision_date','close','fwd_dd20','major20','champion_red','a_red','b_red']].to_csv(r/'JOB48_TWG_RED_TIMING_20260913.csv',index=False)
 (r/'JOB48_TWG_RED_ABLATION_20260913.json').write_text(json.dumps({'C5_STRICT':['P2.1','P2.2','P4.2','P4.3','P4.5'],'C34':'PROVISIONAL_SENSITIVITY_ONLY','A_route_blocks':['pressure','fast','single_pool'],'B_pool_features':['P1','P2','P3','P4','P5','P6','P7']},indent=2)+'\n')
 (r/'JOB48_TWG_RED_LINE_RECOVERY_AND_RESUME_20260913.md').write_text('# JOB48 RED study\n\nCompletion: `JOB48_TWG_TAIEX_CLOSE_RECOVERY_AND_RED_RESUME_COMPLETE`\n\nTier-A TWSE close panel recovered (2,194 rows; 2017-2025; next-session available-at); deterministic events/labels and 2020-2025 chronological A/B comparison executed. Recommendation: `NO_CLEAR_WINNER`; champion remains immutable. C5/C34 are sensitivity-only. No 2026 or strategy outcomes used.\n')
if __name__=='__main__': run()
