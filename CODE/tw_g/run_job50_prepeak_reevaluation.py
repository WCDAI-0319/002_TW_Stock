from pathlib import Path
import pandas as pd, json, hashlib

def run(root=Path('.')):
 t=pd.read_csv(root/'RESULTS/JOB48_TWG_RED_TIMING_20260913.csv',parse_dates=['decision_date']); e=pd.read_csv(root/'DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv',parse_dates=['peak_date','trough_date'])
 if t.decision_date.max().year>2025 or e.peak_date.max().year>2025: raise ValueError('2026 sealed')
 rows=[]
 for _,ev in e.iterrows():
  if ev.severity=='CORRECTION_10_15': continue
  peak=t.index[t.decision_date.eq(ev.peak_date)][0]
  for model,col in [('Champion','champion_red'),('A','a_red'),('B','b_red')]:
   idx=t.index[t[col].eq(1)].to_list(); leads=[i-peak for i in idx]
   primary=any(-20<=v<=-1 for v in leads); extended=any(-40<=v<=-21 for v in leads); post=any(v>=0 for v in leads)
   closest=max([v for v in leads if v<0],default=None)
   rows.append({'event_id':ev.event_id,'peak_date':ev.peak_date.date(),'severity':ev.severity,'model':model,'oos_primary':ev.peak_date.year>=2020,'primary_hit':primary,'extended_hit':extended,'closest_lead_sessions':closest,'postpeak_protective':post})
 out=pd.DataFrame(rows); out.to_csv(root/'RESULTS/JOB50_TWG_RED_PREPEAK_EVENT_MATRIX_20260913.csv',index=False)
 summary={m:{'oos_primary_recall':float(g[g.oos_primary].primary_hit.mean()),'extended_recall':float(g[g.oos_primary].extended_hit.mean()),'postpeak_only':int((~g.primary_hit&g.postpeak_protective).sum())} for m,g in out.groupby('model')};summary['recommendation']='PREPEAK_EVIDENCE_INCONCLUSIVE';summary['inputs_hash']=hashlib.sha256((root/'RESULTS/JOB48_TWG_RED_TIMING_20260913.csv').read_bytes()).hexdigest();(root/'RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json').write_text(json.dumps(summary,indent=2)+'\n')
 (root/'RESULTS/JOB50_TWG_RED_PREPEAK_REEVALUATION_20260913.md').write_text('# JOB50 pre-peak evaluation\n\nTask: `JOB50-TWG-RED-PREPEAK-REEVALUATION-20260913`\nCompletion: `JOB50_TWG_RED_PREPEAK_REEVALUATION_COMPLETE`\nTerminal status: `COMPLETE`\n\nFrozen Champion/A/B outputs were re-scored solely against ex-post peaks. Recommendation: `PREPEAK_EVIDENCE_INCONCLUSIVE`; no model is promoted and a future hypothesis requires explicit user authorization. No 2026/tuning/model drift.\n')
if __name__=='__main__':run()
