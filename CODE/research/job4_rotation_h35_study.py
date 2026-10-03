"""Exact predeclared H35 integrated controls through the unchanged wallet owner."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from CODE.research import job4_rotation_extended_study as common
from CODE.research.job4_rotation_replay import TASK,ReplayChain
CanonicalMakeChains=common.make_chains
SPEC=dict(unit_id='W13_H35_COMPARISON',protocol='RESULTS/'+TASK+'/w13-h35-definition.json',report='RESULTS/'+TASK+'/w13-h35-comparison.json',output='DATA/derived/job4_capital_rotation_20261002/w13_h35')
def run_h35(repo,*,progress=None):
 if 'h35' in common.STUDIES or common.ReplayChain is not ReplayChain or common.make_chains is not CanonicalMakeChains:raise ValueError('isolated canonical H35 owner required')
 common.STUDIES['h35']=SPEC
 try:return common.run_study(repo,'h35',progress=progress)
 finally:del common.STUDIES['h35']
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);args=p.parse_args();report=run_h35(args.repo,progress=lambda p:print(json.dumps(p),flush=True));print(json.dumps({k:report[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True);raise SystemExit(common.study_exit_code(report))
