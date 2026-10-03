"""Actual funding-exclusion diagnostics through the unchanged wallet owner."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from CODE.research import job4_rotation_extended_study as common
from CODE.research.job4_rotation_replay import ReplayChain as CanonicalReplayChain
from CODE.research.job4_rotation_feasible_band import FeasibleBandChain,BAND_POLICY

CanonicalMakeChains=common.make_chains

def exact_make_chains(cases,*args,**kwargs):
 for case in cases:
  cell=case['cell'];policy=cell.get('g_band_policy')
  if policy not in (None,BAND_POLICY) or (policy is not None and cell.get('admission_policy') is not None):
   raise ValueError('unknown or mixed exclusion admission/band definition')
 return CanonicalMakeChains(cases,*args,**kwargs)

def exact_chain_owner(cell,*args,**kwargs):
 policy=cell.get('g_band_policy')
 if policy not in (None,BAND_POLICY):raise ValueError('unknown actual exclusion band definition')
 cls=FeasibleBandChain if policy else CanonicalReplayChain
 return cls(cell,*args,**kwargs)

def run_exclusion(repo,*,progress=None):
 if common.ReplayChain is not CanonicalReplayChain or common.make_chains is not CanonicalMakeChains:raise ValueError('isolated canonical factory required')
 common.ReplayChain=exact_chain_owner;common.make_chains=exact_make_chains
 try:report=common.run_study(repo,'exclusion',progress=progress)
 finally:common.ReplayChain=CanonicalReplayChain;common.make_chains=CanonicalMakeChains
 path=Path(repo)/common.STUDIES['exclusion']['report']
 # Use the owner's NumPy-safe JSON projection. Its generic metric helper
 # marks attribution subtraction as no removal; this actual diagnostic
 # caller explicitly records the real funding-exclusion replay context.
 report=json.loads(path.read_text())
 for m in report['metrics'].values():
  if not m.get('actual_removal_replay') or not m.get('exclusion_codes'):
   raise ValueError('actual nonempty funding-exclusion evidence required')
  m['largest_contributor_removal_replay_performed']=True
 report['diagnostic_context']='Posthoc contributor funding removal only; preserved source Main witnesses,unchanged score/routing/clock/quantity/fees. Not decision-time alpha,not Candidate adoption.'
 path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);args=p.parse_args();report=run_exclusion(args.repo,progress=lambda p:print(json.dumps(p),flush=True));print(json.dumps({k:report[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True);raise SystemExit(common.study_exit_code(report))
