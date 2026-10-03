"""Independent research hypothesis; original guard and old Candidate stay intact."""
from __future__ import annotations
import copy,math
from CODE.research.job4_rotation_execution import rebalance_wallet
from CODE.research.job4_rotation_replay import ReplayChain
from CODE.research.job4_rotation_exit_clock import CLOCK

BAND_POLICY='ROUTINE_BAND_ONLY_IF_FILTERED_TARGET_IS_G_FEASIBLE_V3'
BAND_CONFLICTS=frozenset({'routine band hides required G reduction','post-cost G infeasible with locked holdings'})

def guard_compatible_rebalance(wallet,targets,prices,*,band_policy,**parameters):
 if band_policy!=BAND_POLICY:raise ValueError('exact guard-compatible band definition required')
 try:
  result=rebalance_wallet(wallet,targets,prices,**parameters);fallback=False
 except ValueError as error:
  if str(error) not in BAND_CONFLICTS or parameters.get('no_trade_band_bps',0.)<=0:raise
  result=rebalance_wallet(wallet,targets,prices,**{**parameters,'no_trade_band_bps':0.});fallback=True
 return {**result,'g_band_fallback':fallback}

class FeasibleBandChain(ReplayChain):
 """Re-enter the canonical step only after a pure band feasibility rejection.

 The two exact messages originate before rebalance returns. Before that seam,
 ReplayChain has committed only the pure native Exit wallet projection and an
 optional year-carry observation. Restore those two fields, then re-enter the
 unchanged parent with zero routine band for this decision only. No quantity,
 fee, accepted lot, promotion or actual action is counted twice. All other
 guards propagate. This is a separately parameterized Candidate, not a retry
 of the original band experiment or a relaxation of its guards.
 """
 def __init__(self,cell,records,events,bindings,**kwargs):
  band=cell.get('band',0.)
  if (cell.get('g_band_policy')!=BAND_POLICY or cell.get('native_exit_clock')!=CLOCK
      or cell.get('admission_policy') is not None or not isinstance(band,(int,float))
      or isinstance(band,bool) or not math.isfinite(band) or not 0.<band<10000.):
   raise ValueError('exact independently formed positive-band Candidate required')
  if any(r.get('exit_clock_definition')!=CLOCK for r in records.values()):
   raise ValueError('guard-compatible band requires already source-close-bound native records')
  super().__init__(cell,records,events,bindings,**kwargs)
 def step(self,decision_frame,execution_frame):
  before=copy.deepcopy(self.wallet);carries=len(self.carries);band=self.cell['band'];fallback=False
  try:super().step(decision_frame,execution_frame)
  except ValueError as error:
   if str(error) not in BAND_CONFLICTS:raise
   self.wallet=before;del self.carries[carries:];self.cell['band']=0.
   try:super().step(decision_frame,execution_frame);fallback=True
   except Exception:
    self.wallet=before;del self.carries[carries:];raise
   finally:self.cell['band']=band
  self.daily[-1].update(g_band_fallback=fallback,declared_band_bps=band)
