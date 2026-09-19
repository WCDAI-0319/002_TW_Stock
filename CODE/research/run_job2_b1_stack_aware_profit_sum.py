"""B1 stack-aware profit_sum check for retained Stage-2 G light-switch candidates."""
from __future__ import annotations
import argparse, json
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from CODE.research.evaluate_job2_g_composition import apply_g_cap
from CODE.research.optimize_job2_g_light_switch import yearly_reset_proxy
from CODE.tw_g.engine import GEngineControls
from CODE.tw_g.materialize import materialize_foundation

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('daily_ledger','risks','certification','stack_trades','controls','output_dir'):
  p.add_argument('--'+name.replace('_','-'),type=Path,required=True)
 a=p.parse_args(); a.output_dir.mkdir(parents=True,exist_ok=True)
 daily=pd.read_csv(a.daily_ledger); risks=pd.read_csv(a.risks,low_memory=False); cert=pd.read_csv(a.certification); trades=pd.read_csv(a.stack_trades,low_memory=False); controls=pd.read_csv(a.controls)
 if pd.to_datetime(trades.signal_date).dt.year.gt(2025).any(): raise ValueError('2026 sealed')
 rows=[]; yearly=[]
 with TemporaryDirectory(prefix='job2-b1-') as tmp:
  for control in controls.to_dict('records'):
   cid=control.pop('candidate_id'); engine=GEngineControls(**control)
   replay=materialize_foundation(decision_dates=daily.decision_date.astype(str).tolist(),fred_l1=pd.DataFrame(),additional_risks=risks,certification=cert,output_dir=Path(tmp)/cid,source_hashes={},source_evidence_verified=True,write_artifacts=False,engine_controls=engine)
   capped=apply_g_cap(trades,replay['daily_g_ledger_frame']); annual,_=yearly_reset_proxy(capped)
   rows.append({'candidate_id':cid,'mean_yearly_return':annual.yearly_return.mean(),'median_yearly_return':annual.yearly_return.median(),'worst_yearly_return':annual.yearly_return.min(),'mean_year_end_value':annual.year_end_value.mean(),'worst_mdd':annual.mdd.min(),'profit_sum_ntd':annual.yearly_profit_sum_ntd.sum(),'utilization':annual.capital_utilization_proxy.mean(),'idle_cash':annual.idle_cash_proxy.mean()}); yearly.append(annual.assign(candidate_id=cid))
 metrics=pd.DataFrame(rows)
 for c,w in [('mean_yearly_return',.5),('median_yearly_return',.25),('worst_yearly_return',.25)]: metrics[c+'_rank']=metrics[c].rank(pct=True); metrics[c+'_score']=w*metrics[c+'_rank']
 metrics['stack_aware_score']=metrics[[c+'_score' for c in ('mean_yearly_return','median_yearly_return','worst_yearly_return')]].sum(axis=1)
 selected=metrics.sort_values(['stack_aware_score','worst_yearly_return','candidate_id'],ascending=[False,False,True]).iloc[0].to_dict(); incumbent=metrics[metrics.candidate_id.eq('LIGHT_SWITCH_041')].iloc[0].to_dict()
 dominates=metrics[(metrics.mean_yearly_return.ge(incumbent['mean_yearly_return']))&(metrics.median_yearly_return.ge(incumbent['median_yearly_return']))&(metrics.worst_yearly_return.ge(incumbent['worst_yearly_return']))&((metrics.mean_yearly_return.gt(incumbent['mean_yearly_return']))|(metrics.median_yearly_return.gt(incumbent['median_yearly_return']))|(metrics.worst_yearly_return.gt(incumbent['worst_yearly_return'])))]
 result={'status':'RETAIN_041' if dominates.empty else 'REOPEN_STAGE2_LIGHT_SWITCH_ONLY','incumbent':incumbent,'selected':selected,'dominating_candidate_ids':dominates.candidate_id.tolist(),'basis':'YEARLY_RESET_EQUAL_NOTIONAL_STACK_AWARE_RESEARCH__NOT_PORTFOLIO_NAV','composition':'COMPOSITION_027','uses_2026_outcomes':False}
 metrics.to_csv(a.output_dir/'b1_stack_aware_metrics.csv',index=False); pd.concat(yearly).to_csv(a.output_dir/'b1_stack_aware_yearly_reset.csv',index=False); (a.output_dir/'b1_result.json').write_text(json.dumps(result,indent=2,default=float)+'\n'); print(json.dumps(result,indent=2,default=float))
if __name__=='__main__': main()
