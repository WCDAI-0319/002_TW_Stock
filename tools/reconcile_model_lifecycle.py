"""Deterministic metadata-only historical lifecycle reconciliation (no research imports).

This is a one-task migration, not a Candidate registry. Canonical definitions are
written only to complete MODEL module snapshots. CSV/JSON inputs stay immutable.
"""
from __future__ import annotations

import ast
import copy
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from module_dependency_audit import expected_dependencies

ROOT = Path(__file__).resolve().parents[1]
OUT = 'DATA/derived/gov_model_lifecycle_reconcile_20260930'
TASK = 'GOV-MODEL-LIFECYCLE-RECONCILE-JOB3-JOB4-JOB45-20260930'
BASE = '58cc61e26c8f19de376386d1bb0d6c5d850c2dcc'
REPORT = 'RESULTS/' + TASK + '.md'
PE = 'Portfolio / Execution'
AM = 'Allocation / M'
G = 'G / Market Safety'
DIRS = {'Select':'Select','Entry':'Entry','Profit':'Profit','Exit':'Exit',G:'G_Market_Safety',
        'Crash':'Crash','Recovery':'Recovery',AM:'Allocation_M','Sizing':'Sizing',PE:'Portfolio_Execution'}


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))


def write(path,obj):
    p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def sha(raw):
    return hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()


def binding(path,**extra):
    return {'path':path,'sha256':sha((ROOT/path).read_bytes()),'hash_mode':'UTF8_LF',**extra}


def csvrows(path):
    return list(csv.DictReader(io.StringIO((ROOT/path).read_text(encoding='utf-8-sig'))))


def source_pin(commit,path):
    raw=git('show',commit+':'+path)
    return {'path':path,'git_commit':commit,'git_blob':git('rev-parse',commit+':'+path).decode().strip(),
            'sha256':sha(raw),'hash_mode':'UTF8_LF'}


def assignment(commit,path,name):
    tree=ast.parse(git('show',commit+':'+path).decode('utf-8-sig'))
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError('assignment missing '+name)


def run():
    old_timeline=load(OUT+'/reconciliation_timeline.json') if (ROOT/OUT/'reconciliation_timeline.json').exists() else {}
    old_generated={b['path'] for e in old_timeline.get('events',[]) for b in e['snapshots']}
    chronology=load(OUT+'/chronology_authority.json')
    auth={r['order']:r for r in chronology['events']}
    ancestry=git('rev-list','--reverse','--first-parent',BASE).decode().splitlines()
    positions={c:i for i,c in enumerate(ancestry)}
    for row in auth.values():
        row['commit']=git('rev-parse',row['commit']).decode().strip()
        row['timestamp']=git('show','-s','--format=%cI',row['commit']).decode().strip()
        row['ancestry_index']=positions[row['commit']]
        row['definition_commit']=git('rev-parse',row.get('terminal_commit',row['commit'])).decode().strip()
    assert list(auth)==sorted(auth)
    assert [r['ancestry_index'] for r in auth.values()]==sorted(r['ancestry_index'] for r in auth.values())
    inventory=[]; dispositions=[]; events=[]; groups=defaultdict(list); derived=[]
    sources_seen=set()
    replay_roots={}
    for filename in ['w1_repair_guard_matrix.csv','w2_research_guard_matrix.csv','w2_v2_guard_matrix.csv']:
        for r in csvrows('DATA/derived/job45_dsm_reopen_20260929/'+filename):
            replay_roots[r['candidate_id']]=r['replay_root']

    def add_event(order,cid,owner,affected,definition,disposition,source,identity,*,phase=0,event_type='CANDIDATE_FORMED',baseline=None):
        a=auth[order];eid=f'E{order:02d}.{phase}.{len(events)+1:03d}'
        # A source identity is scoped by original research work unit, not a global alias.
        qualified=f'{a["task_id"]}::{cid}'
        event={'event_id':eid,'event_type':event_type,'candidate_id':qualified,'source_candidate_id':cid,
               'transaction_id':f'{TASK}::H{order:02d}.{phase}',
               'historical_provenance':{k:a[k] for k in ('commit','timestamp','ancestry_index','task_id','effective_job','authority_mode')},
               'definition_commit':a['definition_commit'],'primary_owner':owner,'affected_modules':list(dict.fromkeys([owner,*affected])),
               'definition':definition,'disposition':disposition,'historical_research_baseline':baseline,
               'source_path':source,'source_identity':identity,'requires_model_version':True,
               'phase':phase,'order':order}
        events.append(event);groups[(order,phase)].append(event)
        dispositions.append({'source_path':source,'source_identity':identity,'classification':
                             'BASELINE_CHANGE' if baseline else 'MATERIAL_CANDIDATE','event_id':eid})
        return event

    def synthetic(order,cid,owner,affected,definition,disposition,**kw):
        ident=f'H{order}:{cid}'
        derived.append({'identity':ident,'candidate_id':cid,'requires_model_version':True,
                        'definition':definition,'disposition':disposition,'historical_event_order':order})
        return add_event(order,cid,owner,affected,definition,disposition,OUT+'/historical_event_extractions.json',ident,**kw)

    def add_csv(order,folder,file,key,codes,selector,*,phase=0,config=None):
        path=f'DATA/derived/{folder}/{file}'
        assert path not in sources_seen,path
        sources_seen.add(path)
        inventory.append(binding(path,format='csv',identity_column=key))
        rows=csvrows(path);byid=defaultdict(list)
        for row in rows:byid[row[key]].append(row)
        a=auth[order];pins=[source_pin(a['definition_commit'],'CODE/research/'+code) for code in codes]
        for cid,observations in byid.items():
            result=selector(cid,observations[0])
            if not result[0]:
                dispositions.append({'source_path':path,'source_identity':cid,'classification':result[1],'reason':result[2]})
                continue
            owner,affected,disp=result[1:4]
            params=config(cid,observations[0]) if config else observations[0]
            definition={'parameters_or_exact_catalog_record':params,'source_implementation':pins,
                        'source_catalog':binding(path),'source_identity':cid,
                        'reproduction_contract':'Checkout the pinned historical commit; select this exact catalog identity using the pinned runner/configuration. Do not substitute the current engine or mix carriers. Original terminal report owns eligibility and outcome; no research is rerun by this migration.',
                        'observed_evidence_rows':observations,
                        'data_trust':'PIT_PROXY_RESEARCH_ONLY','uses_2026_outcomes':False}
            fingerprint=f'DATA/derived/{folder}/replays/{cid}/candidate_input_fingerprint.json'
            if folder=='job45_dsm_reopen_20260929' and cid in replay_roots:
                fingerprint=replay_roots[cid]+f'/replays/{cid}/candidate_input_fingerprint.json'
            if (ROOT/fingerprint).is_file():
                definition['original_replay_fingerprint']={'binding':binding(fingerprint),'record':load(fingerprint)}
                definition['source_implementation_role']='Historical checkout implementation; original replay fingerprint, including preserved engine version, takes precedence for numeric evidence.'
                record=load(fingerprint)
                expected=record.get('engine_sha256')
                choices=['CODE/research/run_job4_target_weight_portfolio.py',
                         'HISTORY/backup/2026-09-28-job4-baseline-v3/CODE/research/run_job4_target_weight_portfolio.py',
                         'DATA/derived/job45_dsm_reopen_20260929/w2_v1_source_snapshot/run_job4_target_weight_portfolio.py',
                         'CODE/research/run_job45_integrated_portfolio_engine.py']
                choices += [f'CODE/research/run_job45_integrated_portfolio_engine_v{i}.py' for i in range(1,5)]
                matches=[]
                if expected:
                    for p in choices:
                        check=subprocess.run(['git','cat-file','-e',a['definition_commit']+':'+p],cwd=ROOT,capture_output=True)
                        if check.returncode:continue
                        raw=git('show',a['definition_commit']+':'+p)
                        lf=raw.replace(b'\r\n',b'\n')
                        modes={'RAW_GIT_BYTES':hashlib.sha256(raw).hexdigest(),'UTF8_LF':sha(raw),
                               'WINDOWS_CHECKOUT_CRLF':hashlib.sha256(lf.replace(b'\n',b'\r\n')).hexdigest()}
                        if (ROOT/p).is_file():
                            archived=(ROOT/p).read_bytes()
                            if sha(archived)==sha(raw):
                                modes['PRESERVED_CHECKOUT_MIXED_NEWLINES']=hashlib.sha256(archived).hexdigest()
                        if expected in modes.values():
                            matches.append({**source_pin(a['definition_commit'],p),'replay_hash_representation':next(k for k,v in modes.items() if v==expected)})
                    definition['replay_engine_hash_resolution']={'expected_sha256':expected,'matching_historical_sources':matches,
                        'status':'EXACT_MATCH' if matches else 'PIN_PRESERVED_NO_DIRECT_ARCHIVE_MATCH',
                        'limitation':None if matches else 'Original raw replay hash retained, separately from the normalized Git implementation at the historical commit. This migration does not claim raw-byte restoration, newline-only equivalence, or a new replay verification.'}
                    if not matches:
                        definition['reproduction_contract']='Parameters, original replay fingerprint and historical normalized Git source stage are preserved separately. Raw-byte identity is NOT_BYTE_PROVEN where stated; checkout is not claimed to reproduce a missing intermediate raw engine or rerun the archived performance. No new replay is authorized by this metadata migration.'
                        stage_notes={
                            'b42326da3ab9ee657a6096c15fc4863e6a72b589bac242e05246e2fb2b9071c3':
                                {'stage':'ORIGINAL_DSM_BEFORE_CAPFIRST_OR_G_INTERACTION','evidence':'DATA/derived/job45_dynamic_state_machine_20260929/candidate_terminal_summary.csv'},
                            'b6372777496da54ff6b8dfe48c24611252d34d26098b731eefa4f6fb6b193bae':
                                {'stage':'W1_CAPFIRST_BEFORE_W2_G_INTERACTION','evidence':'RESULTS/JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md',
                                 'boundary':'select_strict_cap_first_orders AST preserved in recovered W2-v1 and final engine; this does not prove whole-engine W1 equivalence.'},
                            'fe032cf95258c2f52df075321ff6bad4006efd627fb6255d31fef38d28c8cd9e':
                                {'stage':'W2_V2_OPT_IN_CONTRACT_REPAIR','evidence':'DATA/derived/job45_dsm_reopen_20260929/w2_v2_preregistered_repair.json',
                                 'boundary':'W2-v1 to v2 is a substantive opt-in change, never merely a newline rewrite.'}}
                        definition['historical_source_stage']=stage_notes.get(expected,{'stage':'ORIGINAL_FINGERPRINT_PRESERVED'})
            if len(result)>4:definition['semantics']=result[4]
            add_event(order,cid,owner,affected,definition,disp,path,cid,phase=phase)

    def yes(owner,affected=(),disp='RETAINED_HISTORICAL_RESEARCH_ALTERNATIVE',semantics=None):
        return (True,owner,list(affected),disp,semantics or 'Exact source/catalog definition; not production Freeze.')

    def no(reason,kind='DIAGNOSTIC_ONLY'):
        return (False,kind,reason)

    # Job3 is a domain-reviewed extraction, including explicit no-change and rejected paths.
    job3=load(OUT+'/job3_inventory.json')
    bycommit={r['commit'][:8]:order for order,r in auth.items()}
    job3events={}
    for row in job3['rows']:
        order=bycommit[row['commit'][:8]]
        ev=synthetic(order,row['candidate_id'],row['primary_owner'],row['affected_modules'],
                     {'exact_definition':row['definition'],'source_evidence':row['evidence'],
                      'domain_review_record':row,
                      'domain_inventory':binding(OUT+'/job3_inventory.json'),
                      'reproduction_revision':auth[order]['commit']},row['disposition'],
                     event_type='RESEARCH_BASELINE' if 'BASELINE' in row['disposition'] else 'CANDIDATE_FORMED')
        job3events[row['candidate_id']]=ev
    for cat in job3['catalog_coverage']:
        path=cat['path']
        if not (ROOT/path).is_file():
            assert cat.get('identities') is None, cat
            continue
        rows=csvrows(path)
        keys=[k for k in rows[0] if set(r[k] for r in rows)==set(cat['identities'])]
        assert keys,('identity key missing',path)
        inventory.append(binding(path,format='csv',identity_column=keys[0]))
        for cid,disp in cat['identities'].items():
            if disp=='MATERIAL_ROW' and cid in job3events:
                dispositions.append({'source_path':path,'source_identity':cid,'classification':'MATERIAL_CANDIDATE','event_id':job3events[cid]['event_id']})
            else:
                dispositions.append({'source_path':path,'source_identity':cid,'classification':'DIAGNOSTIC_ONLY','reason':disp+'; see domain inventory and historical report.'})

    add_csv(9,'job4_20260925','candidate_registry.csv','candidate_id',['build_job4_g_conditioned_entry.py'],
            lambda c,r:yes('Entry',[PE],'REJECTED_AFTER_ROBUSTNESS_VALIDATION',r['definition']) if c=='JOB4_GCOND_ENTRY_DELAY1' else
            no('Round-one bounded screening/reference; '+r['round1_disposition']+' / '+r['validation_disposition'],
               'REUSED_UNCHANGED' if c=='JOB4_NOOP' else 'DIAGNOSTIC_ONLY'))
    # Exact JSON and runner functions are pinned below for integrated search/lifecycle.
    add_csv(10,'job4_final_integrated_20260926','candidate_registry_and_rejection_ledger.csv','candidate',
            ['run_job4_final_integrated_search.py'],
            lambda c,r:no(r['reason']) if r['status'] in {'not_activated','adjacent_control'} else
            yes('Exit' if c.startswith('exit') else AM,[AM,PE] if c.startswith('exit') else [PE],r['status'],r['reason']))
    synthetic(10,'RET20_X_ALLOCATION_034_X_REVENUE_STRONG__EXIT_PLUS_10',PE,[AM,'Exit'],
              {'decision':load('DATA/derived/job4_final_integrated_20260926/decision_summary.json'),
               'sources':[source_pin(auth[10]['definition_commit'],'CODE/research/run_job4_final_integrated_search.py')]},
              'RESEARCH_FINALIST_NOT_FROZEN',event_type='RESEARCH_FINALIST')
    for file in ['a1_im_candidate_comparison.csv','b_add_reduce_comparison.csv','c_lifecycle_comparison.csv']:
        def im_select(c,r,file=file):
            if c.startswith('a1_') and file!='a1_im_candidate_comparison.csv':return no('Same exact-target IM reference reused','REUSED_UNCHANGED')
            if c=='a1_equal_im':return no('Frozen equal score control','REUSED_UNCHANGED')
            if c.endswith(('_weak','_center')) and c!='a1_ret20_center':return no('Parameter neighborhood evidence, not independently retained')
            owner='Exit' if c.startswith('c_') else PE if c.startswith('b') else AM
            return yes(owner,[PE], 'REJECTED_EXECUTION_THROTTLE' if owner==PE else 'RETAINED_LIFECYCLE_OR_IM_RESEARCH')
        add_csv(11,'job4_im_addreduce_lifecycle_20260926',file,'run_id',['run_job4_im_addreduce_lifecycle.py'],im_select)
    synthetic(11,'RET20_M_X_ALLOCATION034_M_X_REVENUE_I__DYNAMIC_PRIOR_CLOSE_TREND20__EXACT_TARGET',PE,[AM,'Exit'],
              {'decision':load('DATA/derived/job4_im_addreduce_lifecycle_20260926/decision_summary.json'),
               'sources':[source_pin(auth[11]['definition_commit'],'CODE/research/run_job4_im_addreduce_lifecycle.py')]},
              'RESEARCH_FINALIST_NOT_FROZEN',event_type='RESEARCH_FINALIST')
    add_csv(14,'job4_preexecution_integration_20260927','g_challenger_comparison.csv','candidate',
            ['run_job4_preexecution_integration.py'],lambda c,r:no(r['source_pit_admissibility']+'; '+r['false_brake_interpretation'],
            'REUSED_UNCHANGED' if c=='CURRENT' else 'DIAGNOSTIC_ONLY'))
    synthetic(14,'FRONT_MIDDLE_BACK_WITH_CURRENT_G',PE,[],
              {'inherited_candidate':'FRONT_MIDDLE_BACK','G':'CURRENT',
               'exact_definition':'RADAR .5; inherited Allocation034 and ret20/revenue score raised to 1.2; Dynamic Trend20 plus D62-F1-D1 BACK; Current G unchanged.',
               'report':source_pin(auth[14]['definition_commit'],'RESULTS/JOB4_PREEXECUTION_INTEGRATION_20260927.md'),
               'lineage':source_pin(auth[14]['definition_commit'],'DATA/derived/job4_preexecution_integration_20260927/exact_lineage_source_manifest.csv')},
              'PRE_EXECUTION_RESEARCH_FINALIST_NOT_FROZEN',event_type='RESEARCH_FINALIST')

    def corrective(c,r):
        material={'ROBUST_SELECT110_SEL070','SELECT075__GLOBAL','COMPOSITE_SELECT_110',
                  'COMPOSITE_SELECT_101','COMPOSITE_SELECT_111','COMPOSITE_RET20_011','COMPOSITE_RET20_101',
                  'COMPOSITE_RET20_110','COMPOSITE_RET20_111','ROBUST_SELECT070_NOCAP','ROBUST_SELECT110_CAP0125',
                  'RET20_TILT150__GLOBAL','RET20_TILT150__GREEN','SIZING001__YELLOW_ORANGE',
                  'ROBUST_FMB_MIDDLE130','G_CLOSURE__EARLY_RISK_ORANGE90','G_CLOSURE__FALSE_BRAKE_YELLOW75'}
        if c not in material:return no('Bounded neighbor/ablation/single-family diagnostic or inherited control; original decision_record retains full evidence; no independent retained Candidate')
        if re.search(r'COST(5|10|25)$',c):return no('Cost sensitivity of same policy; not a new model definition')
        if c.startswith('G_CLOSURE__'):
            return no('Source-rebuilt current G reference','REUSED_UNCHANGED') if c.endswith('CURRENT_REBUILT') else yes(G,[PE],'RETAINED_G_RESEARCH_VARIANT')
        if c in {'FMB_REFERENCE','ROBUST_FMB_REFERENCE'} or c.startswith('ABLATION_') or c in {'BASE','FRONT','MIDDLE','BACK','FRONT_MIDDLE','FRONT_BACK','MIDDLE_BACK','FRONT_MIDDLE_BACK'}:
            return no('Matched inherited FMB reference/causal cell; no independent new live policy','REUSED_UNCHANGED')
        owner='Select' if 'SELECT' in c else 'Sizing' if 'SIZING' in c or 'CAP00' in c else 'Exit' if 'FIXED10' in c or 'BACK__' in c else 'Profit' if 'PROFIT' in c else 'Entry' if 'ENTRY' in c else AM
        affected=[PE]
        if c.startswith('COMPOSITE_SELECT') or c.startswith('ROBUST_SELECT'):affected+=['Select','Sizing']
        if c.startswith('COMPOSITE_'):affected+=['Exit',AM]
        return yes(owner,affected,'RETAINED_RESEARCH_TRADEOFF_NOT_ADOPTED_AT_FORMATION')
    def corrective_config(c,r):
        cfg={'inherited':'FRONT_MIDDLE_BACK; Current G; corrected shared-cash carrier',
             'decision_record':binding('DATA/derived/job4_corrective_gcond_jev_20260927/decision_record.json')}
        if c.startswith('G_CLOSURE__'):
            cfg.update(g_engine_control={'yellow_velocity':75.0} if 'YELLOW75' in c else {'orange_velocity':90.0},
                       other_controls='unchanged locked GEngineControls; CODE/tw_g/engine.py at historical commit')
        elif c.startswith('COMPOSITE_'):
            rank,size,life=map(int,c[-3:]);cfg.update(select_ret20_percentile=.75 if rank and 'SELECT' in c else None,
                ret20_tilt=1.5 if rank and 'RET20' in c else None,tilt_scope='GLOBAL',
                tilt_formula='((1+1.5*(pct-.5))/(1+pct-.5))**1.2',
                yellow_orange_per_code_ceiling=.01 if size else None,fixed_lifecycle_extension=10 if life else None)
        elif c=='ROBUST_FMB_MIDDLE130':cfg.update(front_radar_factor=.5,middle_power=1.3)
        elif c.startswith('RET20_TILT150'):cfg.update(ret20_tilt=1.5,tilt_scope=c.split('__')[1],middle_power=1.2)
        elif c.startswith('SIZING'):cfg.update(yellow_orange_per_code_ceiling=.01)
        else:cfg.update(select_ret20_percentile=.70 if c in {'ROBUST_SELECT110_SEL070','ROBUST_SELECT070_NOCAP'} else .75,
                        yellow_orange_per_code_ceiling=None if c in {'SELECT075__GLOBAL','ROBUST_SELECT070_NOCAP'} else .0125 if 'CAP0125' in c else .01)
        return cfg
    add_csv(15,'job4_corrective_gcond_jev_20260927','candidate_summary.csv','candidate_id',
            ['run_job4_corrective_research.py','job4_corrective_policies.py','run_job4_corrective_composites.py',
             'run_job4_corrective_robustness.py','build_job4_corrective_g_closure.py'],corrective,config=corrective_config)
    # Explicit authorized baseline changes are distinct events, never Freeze changes.
    def baseline(order,name,cid,decision,parameters,affected):
        ev=synthetic(order,cid,PE,affected,{'canonical_research_baseline_identity':name,
                         'definition_parameters':parameters,'decision_record':source_pin(auth[order]['definition_commit'],decision),
                         'source_evidence':[decision],'decision':load(decision)},'CANONICAL_RESEARCH_BASELINE_AT_EVENT__NOT_FROZEN',
                         phase=0,event_type='BASELINE_CHANGED',baseline=name)
        ev['baseline_authorization_evidence']=binding(decision)
        return ev
    baseline(16,'JOB4_RESEARCH_BASELINE_V2','ROBUST_SELECT110_SEL070',
             'DATA/derived/job4_baseline_v2_yellow75_interaction_20260928/decision_record.json',
             {'select_ret20_percentile':.70,'yellow_orange_per_code_ceiling':.01,'G':'CURRENT','FMB':'FRONT.5_MIDDLE1.2_BACK_D62_F1_D1'},['Select','Sizing'])
    add_csv(16,'job4_baseline_v2_yellow75_interaction_20260928','salvage_candidate_long_horizon_comparison.csv','current_candidate_id',
            ['run_job4_baseline_v2_salvage.py'],lambda c,r:yes(AM,[PE],'RETAINED_SALVAGE_RESEARCH') if c.startswith('SALVAGE_') else no('Prior candidate replay on current carrier','REUSED_UNCHANGED'),phase=1)
    add_csv(16,'job4_baseline_v2_yellow75_interaction_20260928','salvage_composite_cell_summary.csv','candidate_id',
            ['run_job4_baseline_v2_salvage.py'],lambda c,r:yes(PE,[AM] if r['mask']!='001' else [],'COMPOSITE_RESEARCH_CANDIDATE' if r['mask']!='001' else 'YELLOW75_V2_INTEGRATION_TRADEOFF') if r['mask'] in {'001','110','111'} else no('Matched factorial cell; inherited component or diagnostic interaction'),phase=1)
    baseline(17,'JOB4_RESEARCH_BASELINE_V3','SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G',
             'DATA/derived/job4_baseline_v3_state_beta_resolver_20260928/baseline_v3_decision.json',
             {'select_ret20_percentile':.70,'front_radar':.5,'middle_power':1.3,'green_ret20_tilt':1.5,
              'G':'FALSE_BRAKE_YELLOW75','yellow_orange_per_code_ceiling':.01,'lifecycle':'inherited FMB BACK'},[AM])
    add_csv(17,'job4_baseline_v3_state_beta_resolver_20260928','alpha_beta_resolver_candidates.csv','candidate_id',
            ['run_job4_baseline_v3_state_beta.py'],lambda c,r:yes('Select',[AM,PE],'MARGINAL_EXPLORATORY_STATE_RESOLVER') if c=='V3_STATE_RESOLVER' else no(r['maturity'],'DIAGNOSTIC_ONLY' if 'BETA' in c else 'REUSED_UNCHANGED'),phase=1)
    strongdesign=load('DATA/derived/job4_v3_strong_market_capture_20260928/bounded_candidate_design.json')
    add_csv(18,'job4_v3_strong_market_capture_20260928','strong_market_candidate_comparison.csv','candidate_id',
            ['run_job4_v3_strong_market.py'],lambda c,r:no('V3 reference or bounded CAP/Sizing/quality probe without retained successor') if c!='V3_SELECT075_REPLACEMENT' else
            yes('Select',[PE],'PROVISIONAL_SELECT075_RESEARCH'),config=lambda c,r:{'select_ret20_percentile':.75,
                'operation':'replace .70 with .75 in V3; no extra YELLOW/ORANGE ceiling',
                'inherited_baseline':'SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G','bounded_design':strongdesign})
    add_csv(19,'job4_v3_capital_priority_coverage_20260928','missing_mechanism_replay_comparison.csv','candidate_id',
            ['run_job4_capital_priority.py','build_job4_signal_time_repeat_metadata.py'],
            lambda c,r:no('Previously formed V3/Select075 reference','REUSED_UNCHANGED') if c in {'V3_GLOBAL','V3_SELECT075_REPLACEMENT'} else
            yes(AM,[PE],'RETAINED_STRICT_RESEARCH_SURVIVOR' if r['survives_strict']=='True' else 'REJECTED_OR_LOCAL_TRADEOFF'),
            config=lambda c,r:{'native_tier_factors':{'RAPID20_HIGH_PRECISION':1.25,'CORE':1,'RADAR':.75},
                'revenue_factors':{'confirmed':1.25,'available_unconfirmed':.75,'missing':1},
                'tier_mode':'I_X_TIER' if 'I_X_TIER' in c else 'I_ONLY' if 'I_ONLY' in c else 'TIER_ONLY' if 'TIER_ONLY' in c else None,
                'repeat_schedule':'DIMINISHING_050_025' if 'DIMINISHING' in c else 'SECOND_ONLY_025' if 'SECOND_ONLY' in c else None,
                'repeat_decision':'signal-close; same-batch safe; confirmed same-lane; first repeat .50 then .25 or first repeat .25 only',
                'carrier':'V3_SELECT075_REPLACEMENT','g':'FALSE_BRAKE_YELLOW75','yellow_orange_per_code_ceiling':.01})
    baseline(20,'JOB4_RESEARCH_BASELINE_V4','TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT',
             'DATA/derived/job4_baseline_autonomy_20260929/decision_record.json',
             {'inherited':'V3_SELECT075_REPLACEMENT','tier_mode':'I_X_TIER','repeat_schedule':'DIMINISHING_050_025',
              'source':[source_pin(auth[20]['definition_commit'],'CODE/research/run_job4_capital_priority.py')]},[AM])
    execpath='CODE/research/run_job45_execution.py';execcfg=assignment(auth[22]['definition_commit'],execpath,'CELLS')
    add_csv(22,'job45_execution_20260929','deterministic_guard_matrix.csv','candidate_id',['run_job45_execution.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:no('Bounded execution screen failed source/liquidity/G admissibility; no lawful new finalist; exact variants preserved as negative diagnostic evidence'),
            config=lambda c,r:{'cell_tuple':execcfg[c],'tuple_fields':['band_bps','per_side_budget','priority','prior_day_volume_fraction_optional','prior_day_inventory_fraction_optional'],'cost_bps':10,'fixed_target':'V4'})
    abcfg=assignment(auth[24]['definition_commit'],'CODE/research/run_job45_execution_abstraction.py','FAMILIES')
    finalists={r['candidate_id'] for r in csvrows('DATA/derived/job45_execution_abstraction_20260929/pareto_finalists.csv')}
    add_csv(24,'job45_execution_abstraction_20260929','research_guard_matrix.csv','candidate_family',
            ['run_job45_execution_abstraction.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:yes(PE,[],'PARETO_RESEARCH_FINALIST_NOT_UNIQUE') if c in finalists else no('BAND05 dominated by Pareto set; no independent retained policy'),
            config=lambda c,r:{'policy_tuple':abcfg[c],'tuple_fields':['band_bps','per_side_budget','priority_mode','track'],
                               'execution_abstraction':'CONTINUOUS_FRACTIONAL_EQUIVALENT','cost_bps':[5,10,25],
                               'capacity_gate':False,'integer_rounding':False,'fixed_target':'V4','production_certified':False})
    a10_survivors={r['candidate_id'] for r in csvrows('DATA/derived/job45_action10_reopen_20260929/serious_survivor_cost_sensitivity.csv')}
    add_csv(25,'job45_action10_reopen_20260929','research_candidate_catalog.csv','candidate_id',
            ['run_job45_action10_research.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:no('Factorial attribution or bounded one-axis diagnostic; not a serious-survivor policy') if c not in a10_survivors else
            yes(PE,['Entry','Exit',AM],'UNIQUE_ROUTINE_ACTION10_RESEARCH_FINALIST' if c=='A10_Q90_D10_ADV25' else 'RETAINED_OR_DOMINATED_RESEARCH_ALTERNATIVE'))
    add_csv(26,'job45_dynamic_state_machine_20260929','candidate_catalog.csv','candidate_id',
            ['run_job45_dynamic_state_machine.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:yes(PE,['Entry','Exit',AM,'Sizing'], 'HIGHEST_WEALTH_RESEARCH_FINALIST' if c=='DSM_K1' else
                          'HISTORICAL_GUARD_REJECTION_SUBJECT_TO_LATER_CAPFIRST_REPAIR' if c in {'DSM_K8','DSM_K10'} or 'EXP' in c else 'RETAINED_RESEARCH_TRADEOFF')
            if c in {'DSM_K1','DSM_K3','DSM_K5','DSM_K5_GSCALED'} else no('Bounded parameter/expansion diagnostic or rejected mandatory Action10 path; exact catalog retained'))
    add_csv(27,'job45_dsm_reopen_20260929','w1_repair_candidate_catalog.csv','candidate_id',
            ['run_job45_dsm_reopen.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:no('Neighborhood, Run1 matched attribution, or rejected expansion diagnostic; not independently retained live Candidate') if c not in {'DSM_K1_CAPFIRST_V2','DSM_K3_CAPFIRST_V2','DSM_K5_CAPFIRST_V2','DSM_K8_CAPFIRST_V2','DSM_K10_CAPFIRST_V2','DSM_K3_POWER125'} else
            yes(PE,['Entry','Exit',AM,'Sizing'],'REJECTED_MANDATORY_LIFECYCLE_ACTION10' if 'EXP' in c else 'CAPFIRST_REPAIRED_RESEARCH_CANDIDATE'),phase=0)
    add_csv(27,'job45_dsm_reopen_20260929','w2_candidate_catalog.csv','candidate_id',
            ['run_job45_g_dsm_interaction.py','job45_g_dsm_interaction.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:no('Same-rule reference or bounded mechanism attribution; original ranking eligibility and all results retained') if c not in {'W2_EXPOSURE_DOWN_WEAK90','W2_K_DOWN_WEAK2','W2_K_FASTDOWN_WEAK2','W2_INTEGRATED_K2_HOLD05'} else
            yes(PE,['Entry','Exit',AM,'Sizing'],'INTERACTION_RESEARCH_ONLY_NOT_G_REDEFINITION'),phase=1)
    w2cfg={r['candidate_id']:r for r in csvrows('DATA/derived/job45_dsm_reopen_20260929/w2_v2_recent/w2_candidate_catalog.csv')}
    add_csv(27,'job45_dsm_reopen_20260929','w2_v2_candidate_summary.csv','candidate_id',
            ['run_job45_g_dsm_interaction.py','job45_g_dsm_interaction.py','run_job4_target_weight_portfolio.py'],
            lambda c,r:no('K1 reference or bounded contract/hold neighbor; exact six-cell evidence retained') if c not in {'W2_K_RECENTDOWN5_WEAK2_CONTRACT','W2_INTEGRATED_RECENTDOWN5'} else yes(PE,['Entry','Exit',AM,'Sizing'],
            'CONDITIONAL_K_RESEARCH_FINALIST_NOT_ADOPTED' if c=='W2_K_RECENTDOWN5_WEAK2_CONTRACT' else 'RETAINED_CONTRACT_CORRECTED_INTERACTION'),phase=2,config=lambda c,r:w2cfg[c])
    integrated=load('DATA/derived/job45_integrated_reopen_20260930/candidate_catalog.json')
    integrated_material={'BRIDGE_K1_MAIN','DEDUP_K1_MAIN','DEDUP_INT_K1_MAIN','BRIDGE_K3_MAIN','BRIDGE_K1_V3_MAIN',
        'NO_REPEAT_K1_MAIN','BRIDGE_SOFT_SAFE_MAIN','BRIDGE_SOFT_SAFE_STRICT_ACT','BRIDGE_SOFT_SAFE_FORCED_ACT',
        'BRIDGE_SOFT_V3_MAIN','BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY','BRIDGE_SOFT_SAFE_NO_REPEAT_FULL'}
    add_csv(28,'job45_integrated_reopen_20260930','integrated_candidate_summary.csv','candidate_id',
            ['run_job45_integrated_reopen.py','run_job45_integrated_portfolio_engine.py','job45_integrated_score.py','job45_run1_transfer.py'],
            lambda c,r:no('Cost sensitivity, unchanged reference, mechanism ablation or rejected unguarded/staged prototype; '+r['status']) if c not in integrated_material else
            yes(PE,[AM,'Entry','Exit','Sizing'],r['status']+'__NOT_ADOPTED'),config=lambda c,r:integrated[c])

    # Original source catalogs are exhaustive. Extracted baseline/domain rows form a
    # typed migration input, never an independent current Candidate registry.
    write(OUT+'/historical_event_extractions.json',{'role':'AUDIT_EXTRACTION_NOT_CANONICAL_CANDIDATE_REGISTRY','rows':derived})
    inventory.append(binding(OUT+'/historical_event_extractions.json',format='json',records_pointer='/rows',identity_key='identity',materiality_key='requires_model_version'))
    event_types={e['event_id']:e['event_type'] for e in events}
    coverage=[{'coverage_id':f'C{i:04d}','source_path':d['source_path'],'source_identity':d['source_identity'],
               'requires_model_version':bool(d.get('event_id')),'expected_classification':d['classification'],
               'expected_event_id':d.get('event_id'),'expected_event_type':event_types.get(d.get('event_id'))}
              for i,d in enumerate(dispositions,1)]
    write(OUT+'/formation_coverage.json',{'role':'TYPED_AUDIT_DISPOSITIONS_NOT_CANDIDATE_REGISTRY','rows':coverage})
    inventory.append(binding(OUT+'/formation_coverage.json',role='FORMATION_COVERAGE',format='json',records_pointer='/rows',identity_key='coverage_id',materiality_key='requires_model_version'))
    for row in coverage:
        d={'source_path':OUT+'/formation_coverage.json','source_identity':row['coverage_id'],
           'classification':row['expected_classification']}
        if row['expected_event_id']:d['event_id']=row['expected_event_id']
        else:d['reason']='Typed cross-check of original reviewed disposition; '+row['source_identity']
        dispositions.append(d)
    snapshots={};latest={};v2hashes={}
    deps=csvrows('DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv')
    for module,folder in DIRS.items():
        path=f'MODEL/modules/{folder}/V2/MODULE_VERSION.json';obj=load(path)
        v2hashes[path]=hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
        for c in obj['candidates']:c.setdefault('candidate_id',c.get('identity'))
        snapshots[module]=obj;latest[module]=path
    canonical_research=None;timeline=[];written=[]
    for (order,phase),batch in sorted(groups.items()):
        affected=sorted({m for ev in batch for m in ev['affected_modules']})
        newpaths={m:f'MODEL/modules/{DIRS[m]}/V{int(snapshots[m]["version"][1:])+1}/MODULE_VERSION.json' for m in affected}
        basechange=next((e for e in batch if e['historical_research_baseline']),None)
        if basechange:canonical_research={'identity':basechange['historical_research_baseline'],'candidate_id':basechange['candidate_id'],
                                        'canonical_candidate_snapshot':newpaths[basechange['primary_owner']],
                                        'authority':basechange['historical_provenance'],'status':'CANONICAL_RESEARCH_BASELINE__PIT_PROXY_ONLY__NOT_FROZEN'}
        for module in affected:
            old=snapshots[module];obj=copy.deepcopy(old);obj['version']=newpaths[module].split('/')[-2]
            obj['previous_version']=latest[module]
            obj['reference_dependencies']={lane:sorted(expected_dependencies(deps,module,lane)) for lane in obj['lanes']}
            obj['research_state']={'canonical_research_baseline_at_event':copy.deepcopy(canonical_research),
                'freeze_current_unchanged':True,'baseline_scope':'Historical as of this transaction; later candidates do not replace approved baseline.',
                'maturity':'PIT_PROXY_RESEARCH_ONLY','production_authorized':False,'uses_2026_outcomes':False}
            for ev in batch:
                if module not in ev['affected_modules']:continue
                candidate={'candidate_id':ev['candidate_id'],'identity':ev['source_candidate_id'],
                    'lifecycle':'CANDIDATE','disposition':ev['disposition'],
                    'research_role':'HISTORICAL_BASELINE_AT_FORMATION_EVENT' if ev['historical_research_baseline'] else 'HISTORICAL_RESEARCH_CANDIDATE',
                    'source_candidate_id':ev['source_candidate_id'],'historical_provenance':ev['historical_provenance'],
                    'reconciliation_task':TASK,'reconciled_on':'2026-09-30','evidence':ev['source_path'],
                    'reference_dependencies':copy.deepcopy(obj['reference_dependencies']),
                    'uses_2026_outcomes':False,'freeze_authorized':False}
                if module==ev['primary_owner']:candidate['definition']=ev['definition']
                else:candidate['canonical_candidate_snapshot']=newpaths[ev['primary_owner']]
                obj['candidates']=[c for c in obj['candidates'] if c['candidate_id']!=candidate['candidate_id']]+[candidate]
            obj['validation']={'task_id':TASK,'transaction_id':batch[0]['transaction_id'],
                'event_ids':[e['event_id'] for e in batch if module in e['affected_modules']],
                'status':'PASS','reference_completeness':'PASS','kind':'HISTORICAL_LIFECYCLE_RECONCILIATION',
                'historical_event':batch[0]['historical_provenance'],'reconciliation_date':'2026-09-30',
                'freeze_semantic_identity_unchanged':obj['freeze']==old['freeze'],
                'research_replay_performed':False,'evidence_manifest':OUT+'/terminal_manifest.json'}
            assert obj['freeze']==old['freeze']
            write(newpaths[module],obj);snapshots[module]=obj;latest[module]=newpaths[module];written.append(newpaths[module])
        for ev in batch:
            ev['snapshots']=[binding(newpaths[m],module=m) for m in ev['affected_modules']]
            timeline.append({k:v for k,v in ev.items() if k!='definition'})
    latest_text=git('show',BASE+':MODEL/LATEST_MODEL.md').decode('utf-8-sig')
    for module,folder in DIRS.items():latest_text=latest_text.replace(f'MODEL/modules/{folder}/V2/MODULE_VERSION.json',latest[module])
    latest_text=latest_text.replace('Status: `FUNCTIONAL_MODULE_VERSION_CUTOVER__JOB2_LIFECYCLE_FROZEN__PIT_PROXY_RESEARCH_ONLY__NOT_PIT_CERTIFIED`',
        'Status: `HISTORICAL_LIFECYCLE_RECONCILED__JOB4_5_RESEARCH__JOB2_FREEZE_UNCHANGED__PIT_PROXY_ONLY`')
    latest_text=latest_text.replace('pins this exact V2 composition','pins the original V2 composition (not the latest research composition above)')
    latest_text=latest_text.replace('sealed, and Job3 is not opened by this pointer update.','sealed; this historical pin does not authorize another Job transition.')
    latest_text+='\n## Current Research State (not Freeze)\n\nCanonical research baseline remains `JOB4_RESEARCH_BASELINE_V4`: '
    latest_text+='`TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT`. Its complete definition is in the Portfolio / Execution lineage above.\n\n'
    latest_text+='Later execution Pareto, routine A10, strict DSM, W2 conditional-K, integrated K1/K3 and Soft-K are research Candidates/disposition history, not baseline adoptions.\n\n'
    latest_text+='The Job2 Freeze and all frozen lane definitions are unchanged. Crash and Recovery stay V2 because no new functional Candidate was formed there. '
    latest_text+='G-conditioned downstream actions are not new G definitions. The pre-lock Job4.5 STOPs create no version. Actual ancestry includes Job4 -> Job3 -> Job4 -> Job4.5.\n\n'
    latest_text+=f'Reconciliation evidence: `{REPORT}`; timeline `{OUT}/reconciliation_timeline.json`. These are audit evidence, not a second registry.\n'
    (ROOT/'MODEL/LATEST_MODEL.md').write_text(latest_text,encoding='utf-8',newline='\n')
    write(OUT+'/reconciliation_timeline.json',{'schema_version':1,'task_id':TASK,'base_commit':BASE,
        'authority_timeline':chronology,'events':timeline,'latest_snapshots':latest,
        'unchanged_modules':{m:'No new functional definition; original V2 retained' for m in DIRS if latest[m].split('/')[-2]=='V2'},
        'event_count':len(events),'historical_transaction_count':len(groups),'snapshot_count':len(written),
        'source_disposition_count':len(dispositions),'original_v2_raw_sha256':v2hashes,'uses_2026_outcomes':False})
    scope=load('CENTRAL/ACTIVE_JOB_CONTRACT.json')['governance_reopen']
    scope.update(status='COMPLETE',model_lifecycle_evidence=[x['path'] for x in inventory])
    manifest={'schema_version':1,'task_id':TASK,'mainline_job':'JOB4_5','status':'COMPLETE','terminal_evidence':REPORT,
        'model_lifecycle_terminal_scope':scope,'uses_2026_outcomes':False,'research_replay_performed':False,
        'research_baseline_adopted':False,'freeze_authorized':False,
        'model_lifecycle':{'schema_version':1,'disposition':'MODEL_EVENTS_REGISTERED','evidence_inventory':inventory,
            'source_dispositions':dispositions,'events':timeline,'no_candidate_assertion':None},
        'reconciliation_timeline':binding(OUT+'/reconciliation_timeline.json'),
        'preserved_v2_raw_sha256':v2hashes,'backup_manifest':OUT.replace('DATA/derived/gov_model_lifecycle_reconcile_20260930','HISTORY/backup/2026-09-30-gov-model-lifecycle')+'/manifest.json'}
    write(OUT+'/terminal_manifest.json',manifest)
    contract=load('CENTRAL/ACTIVE_JOB_CONTRACT.json')
    contract['governance_reopen']['model_lifecycle_evidence']=scope['model_lifecycle_evidence']
    write('CENTRAL/ACTIVE_JOB_CONTRACT.json',contract)
    # Only superseded uncommitted outputs of this deterministic migration may be removed.
    for relative in old_generated-set(written):
        path=(ROOT/relative).resolve()
        assert path.is_relative_to((ROOT/'MODEL/modules').resolve()) and path.name=='MODULE_VERSION.json'
        assert not git('ls-files','--',relative).strip(),relative
        assert load(relative)['validation'].get('task_id')==TASK,relative
        path.unlink()
    print(json.dumps({'events':len(events),'transactions':len(groups),'snapshots':len(written),'classifications':len(dispositions),'latest':latest}))


if __name__=='__main__':run()
