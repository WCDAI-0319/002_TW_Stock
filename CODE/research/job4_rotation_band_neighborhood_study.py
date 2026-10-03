"""Local parameter neighborhood transport through the existing band study owner."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from CODE.research import job4_rotation_feasible_band_study as band
from CODE.research.job4_rotation_replay import TASK,ReplayChain
ORIGINAL_SPEC=band.SPEC
SPEC=dict(unit_id='W13_BAND_NEIGHBORHOOD_COMPARISON',protocol='RESULTS/'+TASK+'/w13-band-neighborhood-definition.json',report='RESULTS/'+TASK+'/w13-band-neighborhood-comparison.json',output='DATA/derived/job4_capital_rotation_20261002/w13_band_neighborhood')
def run_neighborhood(repo,*,progress=None):
 if band.SPEC is not ORIGINAL_SPEC or band.common.ReplayChain is not ReplayChain or 'band_guard' in band.common.STUDIES:raise ValueError('isolated exact band owner required')
 band.SPEC=SPEC
 try:
  report=band.run_band_study(repo,progress=progress)
  report['source_identity']='W13_DECLARED_BAND_NEIGHBORHOOD_STUDY'
  report['study_context']='Explicit local band neighborhoods of unchanged G-feasible/ACT/HOW owners; predeclared new parameters,original controls reference-only.'
  (Path(repo)/SPEC['report']).write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
  return report
 finally:band.SPEC=ORIGINAL_SPEC
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);args=p.parse_args();report=run_neighborhood(args.repo,progress=lambda p:print(json.dumps(p),flush=True));print(json.dumps({k:report[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True);raise SystemExit(band.common.study_exit_code(report))
