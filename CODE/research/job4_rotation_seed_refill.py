"""Explicit post-Exit admission Candidate; inherited wallet HOW is unchanged."""
from __future__ import annotations
import pandas as pd
import numpy as np
from CODE.research.job4_rotation_replay import ReplayChain,_date
from CODE.research.job4_rotation_exit_clock import CLOCK
from CODE.research.job4_rotation_execution import close_lots

ADMISSION_POLICY='POST_EXIT_MAIN_SEED_THEN_HELD_PLUS_PROMOTIONS_V2'

class SeedRefillChain(ReplayChain):
    """Allow first Main admission, then restrict incoming Main flags to held stock.

    Observe actual Main after the inherited exact native Exit at this open.
    When none survives, retain the original Main signals/true-empty Activation.
    Otherwise only actual held stock can retain a source Main flag, permitting
    existing Activation promotion. Unheld challengers wait for a later seed.
    Original source frames, exact lot metadata and native Exit rules are retained.
    The preview uses the canonical pure close_lots owner and is never committed.
    """
    def __init__(self,cell,records,events,book_bindings,**kwargs):
        if (cell.get('main')!='fullmarket' or cell.get('native_exit_clock')!=CLOCK
                or cell.get('admission_policy')!=ADMISSION_POLICY):
            raise ValueError('exact seed-and-held admission and source-close clock required')
        if any(r.get('exit_clock_definition')!=CLOCK for r in records.values()):
            raise ValueError('seed preview requires already source-close-bound native records')
        super().__init__(cell,records,events,book_bindings,**kwargs)

    def step(self,decision_frame,execution_frame):
        decision=_date(decision_frame.date.iloc[0]);execution=_date(execution_frame.date.iloc[0])
        if not decision<execution:raise ValueError('decision/open clock ordering')
        if (not pd.to_datetime(decision_frame.date,errors='raise').eq(decision).all()
                or not pd.to_datetime(execution_frame.date,errors='raise').eq(execution).all()):
            raise ValueError('one exact decision/open date per source frame required')
        source_flags=decision_frame.main_entry_eligible
        if not source_flags.map(lambda x:isinstance(x,(bool,np.bool_))).all():
            raise ValueError('source Main flags must be literal booleans before admission filtering')
        quotes=execution_frame.loc[pd.to_numeric(execution_frame.open,errors='coerce').gt(0),['code','open']]
        executable=dict(zip(quotes.code.astype(str),quotes.open.astype(float)))
        exit_ids=[]
        for lot in self.wallet['lots']:
            identity=self.promotions.get(lot['lot_id'],lot['accepted']['identity'])
            if identity in self.records and self.records[identity]['release_date']<=execution:
                exit_ids.append(lot['lot_id'])
        preview=close_lots(self.wallet,exit_ids,executable,cost_bps=self.cost_bps)['wallet']
        main=any(lot['current_pool']=='MAIN' for lot in preview['lots'])
        if main:
            held={lot['accepted']['code'] for lot in preview['lots']}
            adjusted=decision_frame.copy(deep=True)
            adjusted['main_entry_eligible']=source_flags & adjusted.code.astype(str).isin(held)
            suppressed=int((source_flags & ~adjusted.main_entry_eligible).sum())
            phase='HELD_MAIN_AND_PROMOTION_ONLY'
        else:
            adjusted=decision_frame;suppressed=0
            phase='MAIN_SEED' if source_flags.any() else 'WAIT_MAIN_SIGNAL_OR_ACTIVATION'
        super().step(adjusted,execution_frame)
        self.daily[-1].update(refill_admission_phase=phase,
            original_main_signal_rows=int(source_flags.sum()),suppressed_unheld_main_signals=suppressed)
