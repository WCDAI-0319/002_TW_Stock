"""Distinct protocol caller; reuse the canonical table/metric implementation."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import pandas as pd
from CODE.research import job4_rotation_extended_study as common
from CODE.research.job4_rotation_replay import TASK
from CODE.research.job4_rotation_feasible_band import FeasibleBandChain,BAND_POLICY

SPEC=dict(unit_id='W13_FEASIBLE_BAND_COMPARISON',
 protocol='RESULTS/'+TASK+'/w13-feasible-band-definition.json',
 report='RESULTS/'+TASK+'/w13-feasible-band-comparison.json',
 output='DATA/derived/job4_capital_rotation_20261002/w13_feasible_band')

def run_band_study(repo,*,progress=None):
 if 'band_guard' in common.STUDIES:raise ValueError('distinct study key already bound')
 original=common.ReplayChain
 # The existing caller resolves its imported factory at execution. Bind the
 # distinct new factory only for this isolated, sequential research invocation;
 # restore it even on source/guard failure. No source file/body is copied.
 common.ReplayChain=FeasibleBandChain;common.STUDIES['band_guard']=SPEC
 try:report=common.run_study(repo,'band_guard',progress=progress)
 finally:common.ReplayChain=original;del common.STUDIES['band_guard']
 # Reuse the existing caller's JSON projection rather than invent a second
 # scientific NumPy/pandas serialization policy.
 report=json.loads((Path(repo)/SPEC['report']).read_text())
 daily=pd.read_csv(Path(repo)/(SPEC['output']+'/daily.csv.gz'),dtype={'cell':str})
 for key,metric in report['metrics'].items():
  cell,cost=key.rsplit('::COST_',1);f=daily.loc[daily.cell.eq(cell)&daily.cost_bps.eq(float(cost))]
  metric['g_band_fallback_sessions']=int(f.g_band_fallback.fillna(False).sum())
 report['g_band_policy']=BAND_POLICY
 report['g_guard_preserved']='A conflict retries only the same pure revalidated target with zero routine band. Fixed G,all source/quantity/quote/15/accepted/clock/Cash/fee constraints and failure results remain authoritative.'
 (Path(repo)/SPEC['report']).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
 return report

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);args=parser.parse_args()
 report=run_band_study(args.repo,progress=lambda p:print(json.dumps(p),flush=True))
 print(json.dumps({k:report[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True)
 raise SystemExit(common.study_exit_code(report))
