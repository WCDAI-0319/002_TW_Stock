"""Package measured G closure; explicit research lock, never production Freeze."""
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT
from CODE.research.run_job3_general_solution_gxm import sha256


def package():
    annual=pd.read_csv(ROOT/'g_closure_portfolio_annual.csv')
    if len(annual)!=27 or not annual.all_open_cap_invariants_pass.all(): raise ValueError('G_WAVE_INCOMPLETE')
    summary=[]
    for name,b in annual.groupby('candidate_id'):
        b=b[b.year.ge(2018)].set_index('year')
        summary.append({'candidate':name,'mean_return':b.yearly_return.mean(),
            'mean_excess':b.formal_0050_excess.mean(),'excess_ex2020':b.drop(2020).formal_0050_excess.mean(),
            'excess_ex_diagnostic':b.drop([2019,2024,2025]).formal_0050_excess.mean(),
            'return2022':b.loc[2022,'yearly_return'],'mdd2022':b.loc[2022,'mdd'],
            'worst_mdd':b.mdd.min(),'turnover':b.turnover_notional.mean()})
    pd.DataFrame(summary).to_csv(ROOT/'g_closure_portfolio_summary.csv',index=False)
    base=pd.DataFrame(summary).set_index('candidate').loc['G_CLOSURE__CURRENT_REBUILT']
    reasons={}
    for row in summary:
        if row['candidate'].endswith('CURRENT_REBUILT'):continue
        losses=[key for key in ('mean_return','excess_ex2020','excess_ex_diagnostic','return2022','mdd2022','worst_mdd') if row[key]<base[key]-1e-10]
        if not losses: raise ValueError('POTENTIAL_G_SURVIVOR_REQUIRES_REVIEW:'+row['candidate'])
        reasons[row['candidate']]={'not_uniformly_better_dimensions':losses,'decision':'KEEP_CURRENT_RESEARCH_BASELINE; challenger tradeoff preserved'}
    integrity=pd.read_csv('MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv')
    inc=Path('DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay')
    cert=pd.read_csv(inc/'sensor_source_certification_matrix.csv')
    sensors=integrity.merge(cert[['sensor_id','actual_status','actual_reason','lineage_kind','source_provider_or_path','valid_from_available_at','valid_to_available_at']],on='sensor_id',validate='one_to_one',suffixes=('','_replay'))
    roles={'ORIGINAL_OK':'EXACT_INCUMBENT','PROXY_ALLOWED':'ALLOWED_PROXY_INCUMBENT',
           'REDESIGN_AUTHORIZED_EXACT':'EXACT_AUTHORIZED_REDESIGN_INCUMBENT',
           'SEMANTIC_EQUIVALENT_CERTIFIED':'SEMANTIC_EQUIVALENT_REPAIR_INCUMBENT'}
    sensors['closure_role']=sensors.apply(lambda r:roles.get(r.semantic_integrity,'UNRESOLVED_SEMANTICS') if r.actual_status=='PIT_CERTIFIED_MATERIALIZED' else 'UNRESOLVED_SOURCE_OR_SEMANTIC_GAP',axis=1)
    if len(sensors)!=69:raise ValueError('SENSOR_INVENTORY_INCOMPLETE')
    sensors.to_csv(ROOT/'g_69_sensor_closure.csv',index=False)
    g=pd.read_csv(ROOT/'g_closure/CURRENT_REBUILT/daily_g_ledger.csv')
    # Existing slow structural state x existing fast warning routes, not new inferred sensors.
    g['structural_p6_nonhealthy']=g.p6_state.isin(['Weak','NG'])
    g['fast_route']=g.orange_route_b | g.cross_pool_fast_red_a | g.cross_pool_fast_red_b
    g.groupby(['structural_p6_nonhealthy','fast_route'],dropna=False).agg(sessions=('decision_date','size'),mean_cap=('current_cap','mean'),red_days=('g_state',lambda x:x.eq('RED').sum())).reset_index().to_csv(ROOT/'g_structural_fast_interaction.csv',index=False)
    composition=Path('DATA/derived/job2_g_gate/job2_full_composition_20260919/G_COMPOSITION_STAGE_LOCK.json')
    controls=Path('DATA/derived/job2_g_gate/job2_light_switch_20260919/light_switch_candidate_controls.csv')
    lock=json.loads(composition.read_text())
    paths=[Path('CODE/tw_g/engine.py'),Path('CODE/tw_g/materialize.py'),composition,controls,
        inc/'sensor_source_certification_matrix.csv',inc/'sensor_risk_observations.csv',inc/'source_manifest.json',
        ROOT/'g_closure/CURRENT_REBUILT/daily_g_ledger.csv',ROOT/'g_engine_reproduction.csv',
        ROOT/'g_closure_portfolio_annual.csv',ROOT/'g_closure_portfolio_summary.csv',ROOT/'g_early_risk_false_brake_diagnostics.csv',ROOT/'g_69_sensor_closure.csv']
    existing=ROOT/'g_baseline_lock.json'
    first_lock=(json.loads(existing.read_text()).get('initial_lock_recorded_at_utc') or datetime.fromtimestamp(existing.stat().st_ctime,timezone.utc).isoformat()) if existing.exists() else datetime.now(timezone.utc).isoformat()
    record={'status':'JOB4_G_BASELINE_LOCKED_RESEARCH_ONLY','selected':'CURRENT_REBUILT',
        'initial_lock_recorded_at_utc':first_lock,'metadata_revision':'Explicit proxy/equivalent/redesign distinction and portable LF hashes; G states, caps and selection unchanged.',
        'production_freeze':False,'engine_identity':'COMPOSITION_027__LIGHT_SWITCH_015',
        'sensor_set':'g_69_sensor_closure.csv; 36 materialized, 23 acquisition-pending, 10 semantic fail-closed; coverage is time-varying',
        'new_sidecars_admitted':[],'sensor_weights':lock['selected_sensor_weights'],'pool_budgets':lock['selected_pool_budgets'],
        'controls':pd.read_csv(controls).set_index('candidate_id').loc['LIGHT_SWITCH_015'].to_dict(),
        'aggregation':'0.70 weighted mean + 0.30 weighted top-two tail',
        'states_and_caps':{'GREEN':1.,'YELLOW':.8,'ORANGE':.5,'RED':0.,'NA':0.},
        'recovery':'wave2 caps at 0.65 only when not RED; marker is separate from g_state, not a new state; no redesign',
        'recovery_wave2_sessions':int(g.recovery_wave_2.sum()),
        'source_status':'PIT_PROXY_RESEARCH_ONLY; input-specific certification and semantic gaps retained',
        'unresolved_gaps':['pre-2017 SLOOS initial-release history for warmup','HY OAS older archive','dated full-universe breadth/mcap','CAPE historical bytes/vintage','AAII full history/PIT','FINRA actual historical release timing','broken structural slot semantics'],
        'source_attempts':'source_acquisition_attempts.json; no new admissible bytes; missing data not zero risk',
        'sloos_correction':'Already in incumbent. 36 releases -> 21 valid post-warmup; strictly-next Taiwan session. New rescue panel has 20/21 earlier dates; not promoted.',
        'prior_g_conditioned_compatibility':'Exact G state/cap no-op; downstream accounting changed previously, so matched corrected-carrier transfer studies are still required.',
        'rejected_challengers':reasons,'decision_rule':'Keep incumbent unless challenger improves return/robustness without deterioration in downside controls; do not hide tradeoffs.',
        'lineage':[{'path':p.as_posix(),'hash_mode':'UTF8_LF','sha256':hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()} for p in paths]}
    (ROOT/'g_baseline_lock.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({'status':record['status'],'selected':record['selected'],'rejected':reasons},indent=2))

if __name__=='__main__':package()
