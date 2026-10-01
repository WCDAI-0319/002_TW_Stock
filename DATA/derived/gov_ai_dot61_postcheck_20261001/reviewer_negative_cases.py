import sys
sys.dont_write_bytecode = True
import copy, hashlib, json, tempfile, unittest
from pathlib import Path
ROOT=Path(r'C:/Users/User/Desktop/OPEN_AI/TW_Stock')
sys.path.insert(0, str(ROOT))
from tools.work_unit_router import WorkUnit, route_work_unit, NON_AUTOMATIC
from tools.job_controller import resolve_supervisor_action
from tools.job_authority import load_effective_authority
from tools.jev_checkpoints import CheckpointError
from tools.workflow_policy_projection import verify, ProjectionError
TASK='GOV-AI-DOT61-POSTCHECK-20261001'
authority=load_effective_authority(ROOT)
unit=WorkUnit(work_unit_id='POSTCHECK_REVIEW',parent_task_id=TASK,goal='Independent negative runtime review',task_type='architecture')
state={'task_id':TASK,'status':'READY','mainline_job':authority['job'],'base_commit':'b'*40,'expected_base_commit':'b'*40,'input_hash':'a'*40,'expected_input_hash':'a'*40}
rows=[]
def route(**kw):
 return route_work_unit(unit,continuing_owner_handle='read-only reviewer',adviser=lambda _: {'result':{'choice':'NEED_MORE_EVIDENCE'}},**kw)
def auth(selected_profile,**kw):
 x={'parent_task_id':TASK,'work_unit_id':unit.work_unit_id,'profile':selected_profile,'authority':'EXPLICIT_USER_COMMAND'}; x.update(kw); return x
def record(name,passed,observed,scope='regression'):
 rows.append({'case':name,'pass':passed,'observed':observed,'scope':scope})
def rejects(name,**kw):
 try:
  value=route(**kw)
 except CheckpointError as ex: record(name,True,str(ex)); return
 record(name,False,value)
for p in NON_AUTOMATIC:
 for n,a in [('absent',None),('wrong_task',auth(p,parent_task_id='OTHER')),('wrong_unit',auth(p,work_unit_id='OTHER')),('wrong_profile',auth(p,profile='SOL_HIGH')),('advice_not_command',auth(p,authority='JEV_ADVICE'))]:
  rejects(p+'_auth_'+n,user_runtime_override=p,user_runtime_authorization=a)
  evidence={'requested_profile':p,'work_unit_id':unit.work_unit_id,'user_runtime_authorization':a}
  d=resolve_supervisor_action(state,authority,evidence)
  record(p+'_controller_auth_'+n,d['action']=='USER_GATE',d)
 good=route(user_runtime_override=p,user_runtime_authorization=auth(p))
 record(p+'_exact_scope_allowed_unverified',good['effective_profile']==p and good['effective_model_and_reasoning']['verified'] is False,good['effective_model_and_reasoning'])
 neg=route(user_runtime_override=p,user_runtime_authorization=auth(p),verified_runtime={'source':'HOST_RUNTIME_PROBE','available':False})
 record(p+'_negative_capability_fallback',neg['effective_profile']=='SOL_XHIGH' and not neg['effective_model_and_reasoning']['verified'] and neg['manual_runtime_unavailable_verified'],{k:neg[k] for k in ('effective_profile','effective_model_and_reasoning','manual_runtime_unavailable_verified')})
 for recommendation in [p,'RECOMMEND_'+p]:
  result=route_work_unit(unit,continuing_owner_handle='read-only reviewer',adviser=lambda _,r=recommendation: {'result':{'choice':r,'rationale':'negative test'},'confidence':1.0})
  record(p+'_advice_'+recommendation,result['effective_profile']=='SOL_XHIGH' and result['manual_escalation_recommended']==p,result['effective_profile'])
for name,probe in [
 ('unknown_source',{'source':'UNKNOWN','available':True,'model':'gpt-6.1-sol','reasoning':'xhigh'}),
 ('unavailable_automatic',{'source':'HOST_RUNTIME_PROBE','available':False,'model':'gpt-6.1-sol','reasoning':'xhigh'}),
 ('mismatched_model',{'source':'HOST_RUNTIME_PROBE','available':True,'model':'gpt-6-sol','reasoning':'xhigh'}),
 ('mismatched_effort',{'source':'HOST_RUNTIME_PROBE','available':True,'model':'gpt-6.1-sol','reasoning':'high'}),
 ('unknown_available_state',{'source':'HOST_RUNTIME_PROBE','model':'gpt-6.1-sol','reasoning':'xhigh'}),
 ('wrong_boolean_available',{'source':'HOST_RUNTIME_PROBE','available':'true','model':'gpt-6.1-sol','reasoning':'xhigh'}),
]: rejects('host_'+name,verified_runtime=probe)
positive=route(verified_runtime={'source':'HOST_RUNTIME_PROBE','available':True,'model':'gpt-6.1-sol','reasoning':'xhigh'})
record('host_positive_capability',positive['effective_model_and_reasoning']['verified'],positive['effective_model_and_reasoning'])
no_probe=route()
record('no_probe_does_not_claim_activation',not no_probe['effective_model_and_reasoning']['verified'],no_probe['effective_model_and_reasoning'])
for e in [{},{'requested_profile':'ASTRA_HIGH','work_unit_id':unit.work_unit_id},{'requested_profile':'PRO','work_unit_id':unit.work_unit_id,'user_runtime_authorization':auth('PRO')},{'request_2026_outcomes':True},{'requested_job':'JOB5'},{'active_holdings':16},{'ci_pending':True}]:
 a=resolve_supervisor_action(state,authority,{'entry':'DOT',**e}); b=resolve_supervisor_action(state,authority,{'entry':'manual',**e}); record('entry_equivalence_'+str(len(rows)),a==b,a)
for field in ['base_commit','input_hash']:
 changed=dict(state);changed[field]='c'*40
 d=resolve_supervisor_action(changed,authority,{})
 record('stale_'+field,d['action']=='REJECT_CONFLICT',d)
run=dict(state,status='RUNNING',executor_status='ACTIVE')
d=resolve_supervisor_action(run,authority,{'request_new_writer':True})
record('running_second_writer_rejected',d['action']=='REJECT_CONFLICT' and d['writer_start_allowed'] is False,d)
run['executor_status']='INTERRUPTED'
d=resolve_supervisor_action(run,authority,{'recovery_verified':True})
record('interrupted_same_task_resume',d['action']=='RESUME_INTERRUPTED' and d['writer_start_allowed'] is False,d)
for n,delta,e in [
 ('missing_task_identity',{'task_id':None},{}),
 ('mismatched_expected_task',{'expected_task_id':'OTHER'},{}),
 ('active_conflicting_turn',{}, {'active_conflicting_turn':True}),
 ('queued_unconsumed_resume',{'status':'RUNNING','executor_status':'INTERRUPTED'}, {'recovery_verified':True,'queue_consumed':False,'runtime_model':'gpt-6-sol','runtime_effort':'low'}),
]:
 s={**state,**delta}; d=resolve_supervisor_action(s,authority,e)
 record('adapter_gap_'+n,d['action'] in {'REJECT_CONFLICT','WAIT_EXTERNAL_OR_CI'},d,'coverage_gap_probe')
with tempfile.TemporaryDirectory(prefix='twstock-review-projection-') as temporary:
 root=Path(temporary);(root/'CENTRAL').mkdir()
 for file in ['WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json']:
  (root/'CENTRAL'/file).write_bytes((ROOT/'CENTRAL'/file).read_bytes())
 valid=verify(root);record('projection_current_hash',valid['status']=='PASS',valid)
 machine=root/'CENTRAL/SKILL_ROUTING_POLICY.json';original=json.loads(machine.read_text())
 for name,mutate in [
  ('manual_scope',lambda p:p['work_unit_routing']['manual_authorization_scope'].remove('work_unit_id')),
  ('dot_permission',lambda p:p['continuation'].update(permission_layer='DOT_BYPASS')),
  ('runtime_model',lambda p:p['work_unit_routing']['runtime_mapping'].update(SOL_XHIGH=['gpt-6-astra','xhigh'])),
 ]:
  p=copy.deepcopy(original);mutate(p);machine.write_text(json.dumps(p))
  try:verify(root);record('projection_drift_'+name,False,'accepted')
  except ProjectionError as ex:record('projection_drift_'+name,True,str(ex))
output={'reviewer_thread':'01a0f52d-7d56-7d22-9cd1-9699f02bbd69','runtime_metadata':{'model':'gpt-6.1-sol','effort':'xhigh','turn':'01a0f52d-7e5e-7c62-bae4-38bda2e9f6b2'},'task_id':TASK,'rows':rows,'counts':{'regression_total':sum(r['scope']=='regression' for r in rows),'regression_pass':sum(r['scope']=='regression' and r['pass'] for r in rows),'coverage_gaps':sum(r['scope']=='coverage_gap_probe' and not r['pass'] for r in rows)}}
path=Path(__file__).with_name('routing_negative_results.json');path.write_text(json.dumps(output,indent=2))
print(json.dumps({'counts':output['counts'],'result_path':str(path),'nonpass':[r for r in rows if not r['pass']],'host_probe_results':[r for r in rows if r['case'].startswith('host_') or r['case'].startswith('no_probe')]}))
