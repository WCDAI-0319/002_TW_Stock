"""Latest-target portfolio synchronization over the unchanged frozen V5 chain.

Cadence never resets at a calendar boundary. Gross-delta batching considers only
the current validated vector; previews never accumulate deltas or execution age.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path
import numpy as np

from CODE.research import job45_execution_compression_study as direct
from CODE.research.job45_execution_compression import CompressionChain,CompressionPolicy
from CODE.research.job4_rotation_execution import rebalance_wallet as native_rebalance,wallet_value

DISCRETIONARY={'ADD','RANK_DEMOTION_REDUCE','NEW_ENTRY','REPLACEMENT'}


class BatchPolicy(CompressionPolicy):
    def __init__(self,config):
        if not isinstance(config,dict) or not isinstance(config.get('name'),str) or not config['name']:
            raise ValueError('named portfolio batch policy required')
        mode=config.get('mode')
        expected={'name','mode','cadence_sessions'} if mode=='cadence' else {'name','mode','routine_delta_budget_bps','max_wait_sessions'} if mode=='budget' else set()
        if set(config)!=expected:raise ValueError('exact cadence or gross-delta budget parameters required')
        for key in expected-{'name','mode'}:
            v=config[key]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0:
                raise ValueError('positive finite batch parameter required')
            if key!='routine_delta_budget_bps' and int(v)!=v:raise ValueError('integer successful-session parameter required')
        super().__init__({'name':config['name']})
        self.batch_config=copy.deepcopy(config)
        self.last_routine_execution_session=None

    def rebalance(self,wallet,targets,prices,**parameters):
        # The unchanged pure parent validates the ORIGINAL proposal and prepares
        # identity/rank/intent diagnostics before any portfolio deferral.
        original,pending=super().rebalance(wallet,targets,prices,**parameters)
        actual=wallet_value(wallet,prices);nav=actual['nav'];quantities=actual['quantities']
        weights={code:q*prices[code]/nav for code,q in quantities.items()}
        rows={str(row.code):row for row in targets.itertuples(index=False)}
        eligible={code for code,row in rows.items() if str(getattr(row,'reason','')) in DISCRETIONARY and bool(getattr(row,'tradable',True))}
        gross_bps=sum(abs(float(rows[code].target_weight)-weights.get(code,0.)) for code in eligible)*10000.
        age=0 if self.last_routine_execution_session is None else self.session-self.last_routine_execution_session
        phase=self.session%int(self.batch_config['cadence_sessions']) if self.batch_config['mode']=='cadence' else None
        release=(phase==0) if phase is not None else (
            self.last_routine_execution_session is None or gross_bps>=self.batch_config['routine_delta_budget_bps'] or age>=self.batch_config['max_wait_sessions'])
        adjusted=targets.copy(deep=True);suppressed=set();bypass=pending['diagnostic']['compression_bypass']
        if not bypass and not release:
            if set(quantities)-set(rows):bypass='CURRENT_HOLDING_NOT_IN_TARGET_VECTOR'
            else:
                suppressed=set(eligible)
                for code in suppressed:
                    adjusted.loc[adjusted.code.astype(str).eq(code),'target_weight']=weights.get(code,0.)
                positive=adjusted.loc[adjusted.target_weight.gt(1e-12),'code'].astype(str)
                if adjusted.target_weight.sum()>parameters['cap']+1e-10 or positive.nunique()>15:
                    bypass='G_OR_HOLDING_FEASIBILITY'
        if bypass:
            adjusted=targets.copy(deep=True);suppressed.clear()
        changed=not adjusted.equals(targets)
        result=native_rebalance(wallet,adjusted,prices,**parameters) if changed else original
        pending['actual_actions']=copy.deepcopy(result['actions'])
        d=pending['diagnostic'];vector=json.loads(d['target_vector_json'])
        for row in vector:
            row['executed_target_weight']=float(adjusted.loc[adjusted.code.astype(str).eq(row['code']),'target_weight'].iloc[0])
        d.update(target_vector_json=json.dumps(vector,separators=(',',':')),
                 compression_bypass=bypass,routine_target_rows_suppressed=len(suppressed),
                 suppressed_delta_notional=sum(abs(float(rows[code].target_weight)-weights.get(code,0.))*nav for code in suppressed),
                 final_seam_actions=result['action_count'],routine_portfolio_delta_bps=gross_bps,
                 routine_cadence_phase=phase,routine_execution_age=age,
                 previous_actual_routine_execution_session=self.last_routine_execution_session,
                 batch_release=bool(release or bypass),batch_mode=self.batch_config['mode'],
                 latest_validated_target_only=True,gross_delta_accumulated_across_previews=False)
        return result,pending

    def commit(self,pending):
        super().commit(pending)
        if any(a['reason'] in DISCRETIONARY for a in pending['actual_actions']):
            self.last_routine_execution_session=pending['session']


class BatchChain(CompressionChain):
    def __init__(self,cell,records,events,bindings,**kwargs):
        original=copy.deepcopy(cell);base=copy.deepcopy(cell)
        base['compression_policy']={'name':cell['compression_policy']['name']}
        super().__init__(base,records,events,bindings,**kwargs)
        self.cell=original
        self.policy=BatchPolicy(cell['compression_policy'])


def run_batch_study(repo,*,protocol,report,output,unit_id,progress=None):
    repo=Path(repo)
    original=direct.CompressionChain
    direct.CompressionChain=BatchChain
    try:
        result=direct.run_compression_study(repo,protocol=protocol,report=report,output=output,unit_id=unit_id,progress=progress)
    finally:
        direct.CompressionChain=original
    prepared=json.loads((repo/protocol).read_text(encoding='utf8'))
    result.update(source_identity='JOB45_PORTFOLIO_WIDE_BATCH_EXECUTION_STUDY',
                  requires_model_version=True,candidate_formation_count=0,
                  existing_material_architecture_candidates_measured=len(prepared['records']),
                  full_model_definition_owner=prepared['material_model_definition_owner'])
    for row in result['records']:
        row['source_identity']=row['source_identity'].replace('R3_CASE_RESULT::','R4_CASE_RESULT::',1)
        row['requires_model_version']=True
        row['material_architecture_change']=True
    (repo/report).write_text(json.dumps(result,indent=2,ensure_ascii=False,
                                      default=lambda v:v.item() if isinstance(v,np.generic) else str(v))+'\n',encoding='utf8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True)
    for arg in ['protocol','report','output','unit-id']:parser.add_argument('--'+arg,required=True)
    args=parser.parse_args()
    result=run_batch_study(args.repo,protocol=args.protocol,report=args.report,output=args.output,unit_id=args.unit_id,
                           progress=lambda x:print(json.dumps({**x,'study':'job45_portfolio_batch'}),flush=True))
    print(json.dumps({k:result[k] for k in ['state','compared_cases','completed_cases','sessions','failures']}),flush=True)
    raise SystemExit(direct.common.study_exit_code(result))
