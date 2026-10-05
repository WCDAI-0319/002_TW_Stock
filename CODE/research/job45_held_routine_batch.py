"""One held-routine gate over the unchanged frozen-V5 quantity engine.

New-entry/replacement targets remain immediate. Only tradable, already-held
ADD/rank-demotion rows enter the current gross trigger and actual-order clock.
The held-only clock is part of this architecture, not a one-knob cost estimate.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

from CODE.research import job45_portfolio_batch as batch
from CODE.research.job45_execution_compression import CompressionPolicy, CompressionChain
from CODE.research.job4_rotation_execution import rebalance_wallet as native_rebalance, wallet_value

HELD_ROUTINE={'ADD','RANK_DEMOTION_REDUCE'}


class HeldRoutinePolicy(CompressionPolicy):
    def __init__(self, config):
        if not isinstance(config,dict) or config.get('mode')!='held_budget':
            raise ValueError('explicit held-only budget scope required')
        # Reuse the accepted parameter validator without changing that library.
        batch.BatchPolicy({**config,'mode':'budget'})
        super().__init__({'name':config['name']})
        self.held_config=copy.deepcopy(config)
        self.last_held_routine_execution_session=None

    def rebalance(self, wallet, targets, prices, **parameters):
        original,pending=super().rebalance(wallet,targets,prices,**parameters)
        actual=wallet_value(wallet,prices);nav=actual['nav'];quantities=actual['quantities']
        weights={code:q*prices[code]/nav for code,q in quantities.items()}
        rows={str(row.code):row for row in targets.itertuples(index=False)}
        eligible={code for code,row in rows.items() if quantities.get(code,0.)>0
                  and str(getattr(row,'reason','')) in HELD_ROUTINE
                  and bool(getattr(row,'tradable',True))}
        aggregate={code for code,row in rows.items()
                   if str(getattr(row,'reason','')) in batch.DISCRETIONARY
                   and bool(getattr(row,'tradable',True))}
        def gross(codes):
            return sum(abs(float(rows[c].target_weight)-weights.get(c,0.)) for c in codes)*10000.
        held_bps=gross(eligible)
        age=0 if self.last_held_routine_execution_session is None else self.session-self.last_held_routine_execution_session
        release=(self.last_held_routine_execution_session is None
                 or held_bps>=self.held_config['routine_delta_budget_bps']
                 or age>=self.held_config['max_wait_sessions'])
        adjusted=targets.copy(deep=True);suppressed=set();bypass=pending['diagnostic']['compression_bypass']
        if not bypass and not release:
            if set(quantities)-set(rows):
                bypass='CURRENT_HOLDING_NOT_IN_TARGET_VECTOR'
            else:
                suppressed=set(eligible)
                for code in suppressed:
                    adjusted.loc[adjusted.code.astype(str).eq(code),'target_weight']=weights[code]
                positive=adjusted.loc[adjusted.target_weight.gt(1e-12),'code'].astype(str)
                if adjusted.target_weight.sum()>parameters['cap']+1e-10 or positive.nunique()>15:
                    bypass='G_OR_HOLDING_FEASIBILITY'
        if bypass:
            adjusted=targets.copy(deep=True);suppressed.clear()
        result=native_rebalance(wallet,adjusted,prices,**parameters) if not adjusted.equals(targets) else original
        pending['actual_actions']=copy.deepcopy(result['actions'])
        pending['held_routine_codes']=sorted(eligible)
        d=pending['diagnostic'];vector=json.loads(d['target_vector_json'])
        for row in vector:
            row['executed_target_weight']=float(adjusted.loc[adjusted.code.astype(str).eq(row['code']),'target_weight'].iloc[0])
        d.update(target_vector_json=json.dumps(vector,separators=(',',':')),
                 compression_bypass=bypass,routine_target_rows_suppressed=len(suppressed),
                 suppressed_delta_notional=sum(abs(float(rows[c].target_weight)-weights[c])*nav for c in suppressed),
                 final_seam_actions=result['action_count'],routine_portfolio_delta_bps=held_bps,
                 aggregate_routine_portfolio_delta_bps=gross(aggregate),
                 routine_execution_age=age,
                 previous_actual_routine_execution_session=self.last_held_routine_execution_session,
                 batch_release=bool(release or bypass),batch_mode='held_budget',
                 routine_budget_scope='TRADABLE_ALREADY_HELD_ADD_OR_RANK_DEMOTION_ONLY',
                 routine_clock_reset_scope='ACTUAL_HELD_ROUTINE_ORDERS_AFTER_FULL_SUCCESSFUL_STEP',
                 latest_validated_target_only=True,gross_delta_accumulated_across_previews=False,
                 new_entry_replacement_targets_preserved=True)
        return result,pending

    def commit(self, pending):
        super().commit(pending)
        if any(str(a['code']) in pending['held_routine_codes'] and a['reason'] in HELD_ROUTINE
               for a in pending['actual_actions']):
            self.last_held_routine_execution_session=pending['session']


class HeldRoutineChain(CompressionChain):
    def __init__(self, cell, records, events, bindings, **kwargs):
        original=copy.deepcopy(cell);base=copy.deepcopy(cell)
        base['compression_policy']={'name':cell['compression_policy']['name']}
        super().__init__(base,records,events,bindings,**kwargs)
        self.cell=original
        self.policy=HeldRoutinePolicy(cell['compression_policy'])


def run_held_study(repo, *, protocol, report, output, unit_id, progress=None):
    original=batch.BatchChain
    batch.BatchChain=HeldRoutineChain
    try:
        return batch.run_batch_study(Path(repo),protocol=protocol,report=report,
                                     output=output,unit_id=unit_id,progress=progress)
    finally:
        batch.BatchChain=original


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True)
    for arg in ['protocol','report','output','unit-id']:parser.add_argument('--'+arg,required=True)
    args=parser.parse_args()
    result=run_held_study(args.repo,protocol=args.protocol,report=args.report,output=args.output,unit_id=args.unit_id,
                          progress=lambda x:print(json.dumps({**x,'study':'job45_held_routine'}),flush=True))
    print(json.dumps({k:result[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True)
    raise SystemExit(batch.direct.common.study_exit_code(result))
