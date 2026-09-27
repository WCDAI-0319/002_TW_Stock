"""Assemble verified task evidence; semantic review and terminal push remain separate."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT,require_g_lock,checkpoint,immutable_source_hashes
from CODE.research.summarize_job4_corrective import summarize,annuals,PAIRS
from CODE.research.job4_factorial_accounting import build,cube_mappings
from tools.jev_checkpoints import CHECKPOINTS,audit_manifest,evaluate_checkpoint
from tools.research_conclusion_regression_audit import registry_digest

TASK='JOB4-CORRECTIVE-GCOND-JEV-REOPEN-20260927'
REPORT=Path('RESULTS/JOB4_CORRECTIVE_GCOND_JEV_REOPEN_20260927.md')


def sha(path):
    raw=Path(path).read_bytes()
    if Path(path).suffix.lower() in {'.json','.csv','.md','.py','.ps1','.yml','.yaml'}:raw=raw.replace(b'\r\n',b'\n')
    return hashlib.sha256(raw).hexdigest()


def validate_invariants(annual):
    caps=annual.all_open_cap_invariants_pass
    if not caps.map(lambda v:isinstance(v,(bool,np.bool_)) and bool(v)).all():raise ValueError('MISSING_OR_FAILED_CAP_INVARIANT')
    pnl=pd.to_numeric(annual.gross_code_pnl_reconciliation_ntd,errors='raise').to_numpy(float)
    if not np.isfinite(pnl).all() or np.max(np.abs(pnl))>1e-5:raise ValueError('MISSING_OR_FAILED_PNL_RECONCILIATION')


def validate_snapshot(expected,current):
    if not expected or expected!=current:raise ValueError('VERIFIED_RESEARCH_SNAPSHOT_CHANGED')


def validate_decision(decision,candidates):
    finalists=decision.get('finalists')
    if decision.get('task_id')!=TASK or not isinstance(finalists,list) or not finalists:raise ValueError('INVALID_DECISION_IDENTITY')
    ids=[f.get('candidate_id') for f in finalists]
    if len(set(ids))!=len(ids) or not set(ids)<=set(candidates):raise ValueError('UNVERIFIED_FINALIST')


def validate_lifecycle_binding(manifest,live,decision_sha):
    if (manifest.get('task_id')!=TASK or live.get('task_id')!=TASK or manifest.get('decision_sha256')!=decision_sha
        or manifest.get('capability_status')!=live.get('status') or live.get('status')!='JEV_CAPABILITY_BLOCKED'
        or not live.get('failure_class')):raise ValueError('STALE_OR_INCONSISTENT_JEV_EVIDENCE')


def inherited_input_paths():
    root=Path('DATA/derived/job3_loser_dilution_three_stage_20260927')
    return {root/'matched_seven_cell_annual_metrics.csv',root/'matched_cost_sensitivity.csv'}|{
        root/'replays'/f'FRONT_MIDDLE_BACK_COST_{bps}BPS/yearly_metrics.csv' for bps in (5,10,25)}


def research_dependency_paths():
    paths=set(p for p in (ROOT/'replays').rglob('*') if p.is_file())
    paths|=set(Path(p) for p in immutable_source_hashes())
    paths|=set(Path('CODE/research').glob('*job4_corrective*.py'))
    paths|={Path('CODE/research/job4_factorial_accounting.py'),Path('CODE/research/run_job3_general_solution_gxm.py'),Path('CODE/research/run_job4_target_weight_portfolio.py')}
    paths|={ROOT/name for name in ('decision_record.json','g_baseline_lock.json','candidate_summary.csv','yearly_reset_comparison.csv',
        'g_conditioned_module_matrix.csv','g_conditioned_vs_global_controls.csv','leader_capital_routing_comparison.csv',
        'interaction_ablation_matrix.csv','composite_solution_decomposition.csv','parameter_cost_robustness.csv','inherited_exact_cost_sensitivity.csv')}
    paths|={ROOT/name for name in ('matched_finalist_cost_sensitivity.csv','matched_composite_global_control.csv')}
    paths|=inherited_input_paths()
    paths|={ROOT/'legacy_replay_reconciliation.json',Path('CODE/research/reconcile_job4_corrective_legacy_pins.py')}
    return paths


def research_snapshot():
    return {p.as_posix():sha(p) for p in sorted(research_dependency_paths())}


def load_required_pin(directory):
    path=directory/'corrective_input_fingerprint.json'
    if not path.is_file():raise ValueError('COMPLETED_REPLAY_FINGERPRINT_MISSING '+directory.name)
    return path,json.loads(path.read_text())


def validate_pin_provenance(pin,record,sources,policy_digest,pin_digest,is_g,candidate_name=None):
    schema=pin.get('fingerprint_schema',1)
    if schema not in (1,2):raise ValueError('UNSUPPORTED_REPLAY_FINGERPRINT_SCHEMA')
    if schema==2:
        if pin.get('source_hashes')!=sources:raise ValueError('REPLAY_SOURCE_DRIFT')
    else:
        if (record.get('status')!='RECONSTRUCTED_FRAME_MATCH' or record.get('source_hashes')!=sources
            or record.get('fingerprint_file_sha256')!=pin_digest
            or record.get('frame_hashes')!={k:pin[k] for k in ('scored_frame_sha256','g_frame_sha256','labels_sha256')}
            or record.get('policy_sha256')!=pin.get('policy_sha256')):raise ValueError('LEGACY_PROVENANCE_NOT_RECONCILED')
    unused_policy=(schema==1 and candidate_name in {'MIDDLE120__GREEN','SELECT075__GLOBAL'}
        and record.get('candidate_id')==candidate_name and record.get('policy_applicability')=='UNUSED_BY_SCORE_OR_SELECT_TRANSFORMATION'
        and record.get('reconstructed_policy_sha256')==policy_digest)
    if not is_g and not unused_policy and pin.get('policy_sha256')!=policy_digest:raise ValueError('REPLAY_POLICY_DRIFT')


def verify_replay_sources():
    current=immutable_source_hashes()
    legacy=json.loads((ROOT/'legacy_replay_reconciliation.json').read_text())
    if legacy.get('task_id')!=TASK or legacy.get('status')!='PASS':raise ValueError('LEGACY_PROVENANCE_NOT_VERIFIED')
    policy=hashlib.sha256(Path('CODE/research/job4_corrective_policies.py').read_bytes()).hexdigest()
    for result in (ROOT/'replays').glob('*/portfolio_nav_result.json'):
        if (result.parent/'INVALID_PARTIAL.json').exists():continue
        path,pin=load_required_pin(result.parent)
        if pin.get('benchmark_sha256')!=current['DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv']:
            raise ValueError('REPLAY_BENCHMARK_DRIFT')
        validate_pin_provenance(pin,legacy['candidates'].get(path.parent.name,{}),current,policy,sha(path),path.parent.name.startswith('G_CLOSURE__'),path.parent.name)
        # G closure used the preserved no-ceiling/no-injection engine. Its exact
        # annual no-op is checked separately. Do not rewrite historical pins.
        definitions=[('engine_sha256','CODE/research/run_job4_target_weight_portfolio.py'),('runner_sha256','CODE/research/run_job3_general_solution_gxm.py')]
        if path.parent.name.startswith('G_CLOSURE__'):
            definitions=[('engine_sha256',ROOT/'portfolio_engine_before_ceiling.py'),('runner_sha256',ROOT/'replay_wrapper_before_injection.py')]
        for field,code in definitions:
            if pin[field]!=hashlib.sha256(Path(code).read_bytes()).hexdigest():raise ValueError('REPLAY_ENGINE_DRIFT '+path.parent.name)


def prepare():
    require_g_lock();summarize();build()
    a=annuals()
    decision=json.loads((ROOT/'decision_record.json').read_text())
    required=set().union(*(set(m.values()) for m in cube_mappings().values()))
    required|={p for pair in PAIRS for p in pair[1:]}
    required|={'ROBUST_FMB_REFERENCE','ROBUST_FMB_FRONT075','ROBUST_FMB_MIDDLE110','ROBUST_FMB_MIDDLE130','ABLATE_DYNAMIC'}
    required|=set(decision.get('required_robustness_cells',[]))
    if required-set(a.candidate_id):raise ValueError('MISSING_REQUIRED_RESEARCH_CELLS '+str(required-set(a.candidate_id)))
    validate_invariants(a);verify_replay_sources()
    validate_decision(decision,set(a.candidate_id))
    by=a.set_index(['candidate_id','year'])
    for field in ('yearly_return','mdd','mean_effective_holdings','turnover_notional'):
        np.testing.assert_allclose(by.loc['ROBUST_FMB_REFERENCE',field],by.loc['FRONT_MIDDLE_BACK',field],atol=1e-8,rtol=1e-9,equal_nan=True)
    summary=pd.read_csv(ROOT/'candidate_summary.csv')
    summary.loc[summary.candidate_id.str.startswith('ROBUST_')].to_csv(ROOT/'parameter_cost_robustness.csv',index=False)
    old=Path('DATA/derived/job3_loser_dilution_three_stage_20260927/matched_cost_sensitivity.csv')
    costs=pd.read_csv(old)
    costs['evidence_origin']=old.as_posix();costs['reuse_basis']='EXACT_FMB_NOOP_RECONCILIATION; cost engine unchanged'
    costs.to_csv(ROOT/'inherited_exact_cost_sensitivity.csv',index=False)
    matched=[]
    old_root=old.parent/'replays'
    for label,zero,prefix in [('SELECT075','COMPOSITE_SELECT_110','ROBUST_SELECT110_COST'),('SELECT070','ROBUST_SELECT110_SEL070','ROBUST_SELECT070_COST')]:
        for bps in (0,5,10,25):
            candidate=zero if bps==0 else prefix+str(bps)
            contender=by.loc[candidate].loc[2018:2025]
            reference=by.loc['FRONT_MIDDLE_BACK'].loc[2018:2025] if bps==0 else pd.read_csv(old_root/f'FRONT_MIDDLE_BACK_COST_{bps}BPS/yearly_metrics.csv').set_index('year').loc[2018:2025]
            delta=contender.yearly_return-reference.yearly_return
            matched.append({'threshold_family':label,'transaction_cost_bps':bps,'candidate_id':candidate,'candidate_mean_return':float(contender.yearly_return.mean()),
                'fmb_same_cost_mean_return':float(reference.yearly_return.mean()),'matched_mean_alpha':float(delta.mean()),
                'matched_alpha_ex_largest_gain_year':float(delta.drop(delta.idxmax()).mean()),
                'candidate_mean_0050_excess':float(contender.formal_0050_excess.mean()),
                'fmb_same_cost_mean_0050_excess':float(reference.formal_0050_excess.mean()),
                'cost_scope':'DIAGNOSTIC_ONLY; not calibrated transaction friction or Job4.5 action optimization'})
    pd.DataFrame(matched).to_csv(ROOT/'matched_finalist_cost_sensitivity.csv',index=False)
    comparisons=[]
    for label,conditional_id,global_id in [('SELECT075','COMPOSITE_SELECT_110','ROBUST_SELECT110_GLOBAL'),('SELECT070','ROBUST_SELECT110_SEL070','ROBUST_SELECT070_GLOBAL')]:
        conditional=by.loc[conditional_id].loc[2018:2025];global_control=by.loc[global_id].loc[2018:2025]
        comparison=pd.DataFrame({'conditional_return':conditional.yearly_return,'global_return':global_control.yearly_return})
        comparison['threshold_family']=label
        comparison['conditioning_premium']=comparison.conditional_return-comparison.global_return
        comparisons.append(comparison)
    pd.concat(comparisons).to_csv(ROOT/'matched_composite_global_control.csv',index_label='year')
    routing=pd.read_csv(ROOT/'leader_capital_routing_comparison.csv')
    fields=['candidate_id','year','top_decile_codes_signaled','top_decile_codes_held_while_valid',
            'top_decile_funded_rate','top_decile_capital_day_share','mean_effective_holdings',
            'bottom_half_code_pnl_drag_ntd','yearly_return','mdd','mean_gross_utilization','turnover_notional']
    routing=routing.merge(a[fields],on=['candidate_id','year'],how='left',validate='one_to_one')
    routing['funded_rate_definition']='UNIQUE_FIXED_LABEL_CODES_HELD_WHILE_VALID / UNIQUE_FIXED_LABEL_CODES_SIGNALED; NOT_IDENTITY_FILL_RATE'
    routing.to_csv(ROOT/'leader_capital_routing_comparison.csv',index=False)
    verification={'task_id':TASK,'status':'PASS','complete_candidate_count':int(a.candidate_id.nunique()),
        'year_rows':len(a),'required_cells':sorted(required),'matched_families':len(PAIRS),
        'complete_factorial_cubes':len(cube_mappings()),'factorial_dimensions':{k:len(next(iter(v))) for k,v in cube_mappings().items()},'all_cap_invariants_pass':True,
        'fmb_noop_reconciled':True,'max_gross_pnl_reconciliation_abs_ntd':float(a.gross_code_pnl_reconciliation_ntd.abs().max()),
        'invalid_partial_excluded':'replays/BACK__YELLOW_ORANGE/INVALID_PARTIAL.json',
        'uses_2026_outcomes':False,'recorded_at_utc':datetime.now(timezone.utc).isoformat(),
        'runtime':{'python':platform.python_version(),'pandas':pd.__version__,'numpy':np.__version__},
        'verified_snapshot':research_snapshot()}
    (ROOT/'research_package_verification.json').write_text(json.dumps(verification,indent=2)+'\n')
    print(json.dumps({k:v for k,v in verification.items() if k!='verified_snapshot'},indent=2))


def lifecycle():
    decision=json.loads((ROOT/'decision_record.json').read_text())
    model=decision['model_readiness'];data=decision['data_readiness'];runtime=decision['next_runtime_recommendation']
    terminal_facts={'research_verification':json.loads((ROOT/'research_package_verification.json').read_text()),
        'finalists':decision['finalists'],'production_ready':False,'job4_5_authorized':False}
    for name,choices,facts in [
        ('MODEL_READINESS',{'RESEARCH_CANDIDATE':'Research evidence with unresolved promotion limits','PROMOTION_BLOCKED':'Do not promote'},model),
        ('DATA_READINESS',{'BLOCKING_PROMOTION':'Proxy/source gaps block production','MATERIAL_TO_INTERPRETATION':'Preserve scope limitations'},data),
        ('TERMINAL_UNRESOLVED_RISK',{'READY_FOR_USER_GATE':'Completed bounded Job4 research; retain limits','CONTINUE_RESEARCH':'Name a material lawful missing path','DATA_BLOCKED':'Promotion source gate unresolved'},terminal_facts),
        ('NEXT_RUNTIME_RECOMMENDATION',{'COORDINATOR_REVIEW':'Coordinator reviews tradeoffs; no execution authorization','EXECUTOR_ONLY_AFTER_USER_TRANSITION':'Separate user gate required'},runtime)]:
        checkpoint(name,choices,facts)
    records=[]
    for name in CHECKPOINTS:
        path=ROOT/('jev_'+name.lower()+'.json')
        if path.exists():record=json.loads(path.read_text())
        elif name=='TASK_START_CONTEXT':
            # Honest retrospective skip; never invent an invocation at task start.
            record=evaluate_checkpoint(checkpoint=name,input_scope={'scope':'bootstrap and G-first recovery'},
                evidence_hashes={},deterministic_facts={'at_start':'ordered authority path was deterministic; synthetic validation recorded credentials unavailable'},
                skip_reason='deterministic_unique_answer')
            record['timing']='RETROSPECTIVE_SKIP_DOCUMENTATION_NOT_LIVE_START_INVOCATION'
        elif name=='CLEANUP_QUARANTINE_TRIAGE':
            record=evaluate_checkpoint(checkpoint=name,input_scope={'cleanup_authorized':False},evidence_hashes={},
                deterministic_facts={'delete_or_move_archive_quarantine':False,'invalid_partial_preserved':True},skip_reason='no_meaningful_decision')
        else:
            record=evaluate_checkpoint(checkpoint=name,input_scope={'blocker':'Jev environment credential absent'},evidence_hashes={},
                deterministic_facts={'failure_class':'CREDENTIALS_UNAVAILABLE','fallback':'authorized deterministic research'},skip_reason='jev_unavailable')
            record['timing']='RETROSPECTIVE_BLOCKER_SUMMARY; original live-validation evidence retained'
        records.append(record)
    manifest={'schema_version':1,'task_id':TASK,'checkpoints':records,'model_readiness':model,'data_readiness':data,
        'plausible_next_step':True,'next_runtime_recommendation':runtime,'capability_status':'JEV_CAPABILITY_BLOCKED',
        'live_validation_evidence':(ROOT/'jev_live_validation.json').as_posix(),
        'decision_sha256':sha(ROOT/'decision_record.json')}
    audit_manifest(manifest)
    validate_lifecycle_binding(manifest,json.loads((ROOT/'jev_live_validation.json').read_text()),sha(ROOT/'decision_record.json'))
    (ROOT/'jev_lifecycle_checkpoints.json').write_text(json.dumps(manifest,indent=2)+'\n')


def terminal():
    verification=json.loads((ROOT/'research_package_verification.json').read_text())
    if verification['status']!='PASS':raise ValueError('RESEARCH_NOT_VERIFIED')
    validate_snapshot(verification.get('verified_snapshot'),research_snapshot())
    verify_replay_sources()
    registry=json.loads(Path('CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json').read_text())
    decision=json.loads((ROOT/'decision_record.json').read_text())
    validate_decision(decision,set(annuals().candidate_id))
    lifecycle_manifest=json.loads((ROOT/'jev_lifecycle_checkpoints.json').read_text())
    audit_manifest(lifecycle_manifest)
    validate_lifecycle_binding(lifecycle_manifest,json.loads((ROOT/'jev_live_validation.json').read_text()),sha(ROOT/'decision_record.json'))
    if any(lifecycle_manifest.get(k)!=decision[k] for k in ('model_readiness','data_readiness','next_runtime_recommendation')):
        raise ValueError('LIFECYCLE_READINESS_CHANGED')
    review=ROOT/'independent_semantic_review.json';record=json.loads(review.read_text())
    if record.get('status')!='PASS' or record.get('report_sha256')!=sha(REPORT) or record.get('registry_sha256')!=registry_digest(registry):
        raise ValueError('FINAL_SEMANTIC_REVIEW_NOT_BOUND')
    if record.get('research_verification_sha256')!=sha(ROOT/'research_package_verification.json') or record.get('decision_sha256')!=sha(ROOT/'decision_record.json'):
        raise ValueError('SEMANTIC_REVIEW_RESEARCH_OR_DECISION_DRIFT')
    sources={Path(p) for p in immutable_source_hashes()}
    sources|=inherited_input_paths()
    sources|={Path(row['path']) for row in require_g_lock()['lineage']}
    sources|={Path('CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'),REPORT,Path('.github/workflows/governance.yml')}
    sources|=set(Path('CODE/research').glob('*job4_corrective*.py'))
    sources|={Path('CODE/research/job4_factorial_accounting.py'),Path('CODE/research/run_job3_general_solution_gxm.py'),Path('CODE/research/run_job4_target_weight_portfolio.py')}
    sources|=set(ROOT.rglob('*'))
    excluded={'terminal_manifest.json','exact_lineage_source_manifest.csv'}
    lineage=[]
    for path in sorted(p for p in sources if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts):
        lineage.append({'path':path.as_posix(),'sha256':sha(path),'hash_mode':'UTF8_LF' if path.suffix.lower() in {'.json','.csv','.md','.py','.ps1','.yml','.yaml'} else 'RAW_BYTES',
            'role':'EXTERNAL_READ_ONLY_SOURCE' if path.is_absolute() else 'TASK_EVIDENCE_OR_PINNED_INPUT'})
    pd.DataFrame(lineage).to_csv(ROOT/'exact_lineage_source_manifest.csv',index=False)
    manifest={'schema_version':1,'task_id':TASK,'mainline_job':'JOB4','status':'COMPLETE',
        'terminal_state':'JOB4_CORRECTIVE_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5',
        'jev_status':'JEV_CAPABILITY_BLOCKED','jev_integration_complete':False,
        'finalists':decision['finalists'],'registry_sha256':registry_digest(registry),
        'inherited_conclusions':[{k:q[k] for k in ('question_id','status','canonical_conclusion')} for q in registry['questions'] if 'JOB4' in q['scope']],
        'path_claims':[{'question_id':q['question_id'],'path_id':p,'status':q['path_dispositions'][p]} for q in registry['questions'] if 'JOB4' in q['scope'] for p in q['tested_paths']],
        'semantic_review':{'report_path':REPORT.as_posix(),'report_sha256':sha(REPORT),'review_record_path':review.as_posix(),'review_record_sha256':sha(review)},
        'verification':verification,'lineage_manifest':(ROOT/'exact_lineage_source_manifest.csv').as_posix(),
        'lineage_manifest_sha256':sha(ROOT/'exact_lineage_source_manifest.csv'),
        'jev_checkpoint_manifest':(ROOT/'jev_lifecycle_checkpoints.json').as_posix(),
        'uses_2026_outcomes':False,'job4_5_authorized':False,'freeze_authorized':False,'production_promotion_authorized':False,
        'job5_authorized':False,'job6_authorized':False,'quarantine_archive_deletion_authorized':False,
        'data_window':'2017-01-01/2025-12-31','portfolio_basis':'YEARLY_RESET',
        'ingress_blob':'9f78b7371b145392a16d462c376e7f69b0a4a14b','bootstrap_main_sha':'c1a258205ba3d2cdf2f68422992fb98a59ccbd72',
        'bootstrap_governance_ci_run':36323721011}
    (ROOT/'terminal_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','lifecycle','terminal'])
    globals()[p.parse_args().stage]()
