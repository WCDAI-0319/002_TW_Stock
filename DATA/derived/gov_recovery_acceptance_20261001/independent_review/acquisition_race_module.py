import sys
sys.dont_write_bytecode=True
import json,os,copy,hashlib,subprocess,shutil,traceback
from pathlib import Path, PurePosixPath
ROOT=Path(r'C:\Users\User\Desktop\OPEN_AI\TW_Stock')
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools import execution_readiness as er, relocation_validation as rv, host_execution_evidence as he
RESULTS=[]
TASK='REVIEW-NATIVE-OWN-LOCK'
THREAD='01a0f154-2339-7241-9c66-3f0c503c2df4'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd,cwd=None):
 r=subprocess.run([str(x) for x in cmd],cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace'); return r

def git(repo,*args):
 r=run(['git','-C',repo,*args]);
 if r.returncode:raise RuntimeError('git '+repr(args)+' '+r.stderr)
 return r.stdout.strip()
def write(p,t):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t,encoding='utf-8',newline='\n')
def commit(repo,msg):git(repo,'add','-A');git(repo,'commit','-m',msg);return git(repo,'rev-parse','HEAD')
def log(name,data):write(OUT/(name+'.json'),json.dumps(data,indent=2));return data

def check(name,case,fn):
 try:data=fn();entry={'probe':name,'case':case,'disposition':'PASS','details':data}
 except Exception as e:entry={'probe':name,'case':case,'disposition':'FAIL','error':str(e),'traceback':traceback.format_exc()}
 RESULTS.append(entry);print(json.dumps({'probe':name,'disposition':entry['disposition'],'error':entry.get('error')}),flush=True);log('results',RESULTS)
def fixture(name):
 home=OUT/'fixtures'/name;repo=home/'checkout';remote=home/'origin.git';repo.mkdir(parents=True)
 git(repo,'init','-b','main');git(repo,'config','user.name','Independent Acceptance');git(repo,'config','user.email','review@example.invalid')
 write(repo/'.gitignore','tools/.runtime/\n')
 write(repo/'CENTRAL/MAINLINE_AUTHORIZATION.json',json.dumps({'mainline_job':'JOB4','uses_2026_outcomes':False,'freeze_authorized':False,'production_promotion_authorized':False,'quarantine_archive_deletion_authorized':False}))
 write(repo/'CENTRAL/ACTIVE_JOB_CONTRACT.json',json.dumps({'task_id':'PRIOR','status':'COMPLETE','mainline_job':'JOB4','uses_2026_outcomes':False}))
 write(repo/'CENTRAL/ROADMAP.md','## Job 3 - General\n## Job 4 - Integration\n## Job 4.5 - Execution\n')
 base=commit(repo,'independent disposable base');git(repo,'init','--bare',remote);git(repo,'remote','add','origin',remote);git(repo,'push','origin','main')
 git(repo,'checkout','-b','gpt-dispatch')
 meta={'status':'READY','task_id':TASK,'target_repo':str(remote),'target_branch':'main','dispatch_base_commit':base,'mainline_job':'JOB4','reopen_job':'JOB4','uses_2026_outcomes':'false','execution_scope':'ROADMAP_JOB','job_contract':'CENTRAL/ACTIVE_JOB_CONTRACT.json','ingress':'DATA/Download/REVIEW.md','authority_mode':'GOVERNANCE_REOPEN','executor_thread_id':THREAD,'execution_checkout':str(repo)}
 text=''.join(f'{k}: {v}\n' for k,v in meta.items())
 write(repo/'CENTRAL/CODEX_INPUT.md',text);blob=git(repo,'hash-object','CENTRAL/CODEX_INPUT.md')
 write(repo/'CENTRAL/CODEX_JOB_STATE.md',text+f'input_path: CENTRAL/CODEX_INPUT.md\ninput_hash_or_blob: {blob}\ndispatch_parent_commit: {base}\n')
 write(repo/'DATA/Download/REVIEW.md','status: USER_AUTHORIZED_REOPEN\n'+text.replace('status: READY\n','')+'\n# Independent disposable authorization\n')
 ready=commit(repo,'independent ready transaction');git(repo,'push','origin','gpt-dispatch')
 # A foreign ACTIVE control has the same input/task but different original thread.
 git(repo,'checkout','-b','foreign',ready)
 p=repo/'CENTRAL/CODEX_JOB_STATE.md';write(p,p.read_text().replace('status: READY','status: RUNNING').replace(THREAD,'01a0f154-2339-7241-9c66-3f0c503c9999')+f'executor_status: ACTIVE\nrunning_main_base: {base}\nrunning_input_blob: {blob}\n')
 foreign=commit(repo,'same task foreign original thread');git(repo,'push','origin',foreign+':refs/heads/foreign-preserved')
 git(repo,'checkout','-b','base-foreign',ready)
 write(p,p.read_text().replace('status: READY','status: RUNNING')+f'executor_status: ACTIVE\nrunning_main_base: {"f"*40}\nrunning_input_blob: {blob}\n')
 otherbase=commit(repo,'same task foreign base');git(repo,'push','origin',otherbase+':refs/heads/base-preserved')
 git(repo,'checkout','-b','main-race','main');write(repo/'advanced-main.txt','Independent newer main\n');newmain=commit(repo,'independent main advance');git(repo,'push','origin',newmain+':refs/heads/main-preserved');git(repo,'checkout','main')
 return dict(repo=repo,remote=remote,base=base,ready=ready,blob=blob,foreign=foreign,otherbase=otherbase,newmain=newmain)
def sq(v):return "'"+str(v).replace('\\','/').replace("'","'\"'\"'")+"'"
def q(v):return "'"+str(v).replace("'","''")+"'"
def lifecycle(variant,source=ROOT/'tools/do_job_preflight.ps1'):
 f=fixture(variant);repo=f['repo'];remote=f['remote']
 original_hook_text='#!/bin/sh\ncat > '+sq(repo.parent/'original.stdin')+'\nprintf \"%s\\n\" \"$@\" > '+sq(repo.parent/'original.args')+'\n'
 if variant=='original_hook_reject':original_hook_text+='exit 61\n'
 elif variant in {'original_hook_after_advertise_ancestor','original_hook_after_advertise_foreign'}:original_hook_text+='git --git-dir '+sq(remote)+' update-ref refs/heads/gpt-dispatch '+sq(f['ready'] if variant.endswith('ancestor') else f['foreign'])+' || exit 62\nexit 0\n'
 else:original_hook_text+='exit 0\n'
 before_config=sha(repo/'.git/config')
 script=repo/'tools/.runtime/reviewer.ps1'
 lines=[ '$taskNativeGit=(Get-Command git -CommandType Application | Select-Object -First 1).Source',
 '$global:reviewPush=0; $global:reviewWork=0; $global:reviewRemove=0; $global:reviewStateReads=0; $global:reviewFinalFailure=0',f'$reviewVariant={q(variant)}',
 'function git {',
 ' if ($args[0] -eq "worktree" -and $args[1] -eq "add") { $global:reviewWork++ }',
 ' if ($args[0] -eq "worktree" -and $args[1] -eq "remove") { $global:reviewRemove++ }',
 ' if ($global:reviewPush -ge 1 -and $args[0] -eq "show" -and $args[1] -eq "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md") { $global:reviewStateReads++ }',
 ' $injectForeign=(($reviewVariant -eq "helper_read_race" -and $global:reviewStateReads -eq 3 -and $args[0] -eq "show") -or ($reviewVariant -eq "helper_worktree_race" -and $global:reviewWork -eq 2 -and $args[0] -eq "worktree" -and $args[1] -eq "add") -or ($reviewVariant -eq "helper_push_race" -and $global:reviewPush -eq 1 -and $args[0] -eq "-C" -and ($args -contains "push")) -or ($reviewVariant -eq "receipt_race" -and $global:reviewRemove -eq 1 -and $args[0] -eq "worktree" -and $args[1] -eq "remove"))',
 f' if ($injectForeign) {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f["foreign"])} | Out-Null; & $taskNativeGit fetch origin gpt-dispatch | Out-Null }}',
 ' if ($reviewVariant -eq "cleanup" -and $global:reviewRemove -eq 1 -and $args[0] -eq "worktree" -and $args[1] -eq "remove") { & $taskNativeGit -C "C:/unavailable-independent-review" status; return }',
 ' if ($reviewVariant -eq "unreadable" -and $global:reviewPush -ge 1 -and $args[0] -eq "fetch" -and $args[2] -eq "gpt-dispatch") { & $taskNativeGit fetch unavailable-independent-review gpt-dispatch; return }',
 ' if ($reviewVariant -eq "outer_final_transient" -and $global:reviewRemove -eq 1 -and $global:reviewFinalFailure -eq 0 -and $args[0] -eq "fetch" -and $args[2] -eq "gpt-dispatch") { $global:reviewFinalFailure++; & $taskNativeGit fetch unavailable-independent-review gpt-dispatch; return }',
 f' if ($reviewVariant -eq "helper_push_ready_rollback" -and $global:reviewPush -eq 1 -and $args[0] -eq "-C" -and ($args -contains "push")) {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f["ready"])} | Out-Null; & $taskNativeGit fetch origin gpt-dispatch | Out-Null }}',
 f' if ($reviewVariant -eq "acquisition_ancestor_race" -and $global:reviewPush -eq 0 -and $args[0] -eq "-C" -and ($args -contains "push")) {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f["base"])} | Out-Null; & $taskNativeGit fetch origin gpt-dispatch | Out-Null }}',
 ' $reviewOut=& $taskNativeGit @args; $reviewCode=$LASTEXITCODE',
 ' if ($args[0] -eq "-C" -and ($args -contains "push") -and $reviewCode -eq 0) {',
 '  $global:reviewPush++',
 '  if ($global:reviewPush -eq 1) {',
 f'   if ($reviewVariant -in @("main","helper_read_race","helper_worktree_race","helper_push_race","helper_reject","posttransition_ref_race","receipt_race","posttransition_unreadable","helper_push_ready_rollback","original_hook_positive","original_hook_reject","original_hook_after_advertise_ancestor","original_hook_after_advertise_foreign")) {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/main {q(f["newmain"])} | Out-Null }}',
 f'   if ($reviewVariant -eq "foreign_after_publish") {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f["foreign"])} | Out-Null }}',
 f'   if ($reviewVariant -eq "base_after_publish") {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f["otherbase"])} | Out-Null }}',
   f'   if ($reviewVariant -like "original_hook_*") {{ [System.IO.File]::WriteAllText({q(repo/".git/hooks/pre-push")}, {q(original_hook_text)} ) }}',
 f'   if ($reviewVariant -eq "helper_reject") {{ [System.IO.File]::WriteAllText({q(remote/"hooks/pre-receive")},"#!/bin/sh`ncat >/dev/null`nexit 1`n") }}',
 '  }',
 '  if ($global:reviewPush -eq 2) {',
 f'   if ($reviewVariant -eq "posttransition_ref_race") {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f["foreign"])} | Out-Null }}',
 '   if ($reviewVariant -eq "posttransition_unreadable") { $global:reviewVariant="unreadable" }',
 '  }',' }',' $global:LASTEXITCODE=$reviewCode; $reviewOut','}',f'& {q(source)} -RepoPath {q(repo)}','exit $LASTEXITCODE']
 write(script,'\n'.join(lines)+'\n')
 if variant=='prepublication_reject':write(remote/'hooks/pre-receive','#!/bin/sh\ncat >/dev/null\nexit 1\n')
 r=run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',script],repo)
 write(OUT/(variant+'.stdout.txt'),r.stdout);write(OUT/(variant+'.stderr.txt'),r.stderr)
 jsonlines=[line for line in r.stdout.splitlines() if line.startswith('{')];payload=json.loads(jsonlines[-1]) if jsonlines else {}
 git(repo,'fetch','origin','gpt-dispatch','main');head=git(repo,'rev-parse','origin/gpt-dispatch');state=git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md');fp=repo/'tools/.runtime/codex/running_publish_failure.json';failure=json.loads(fp.read_text(encoding='utf-8-sig')) if fp.exists() else {}
 details={**{k:str(v) for k,v in f.items()},'command':['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(script)],'code':r.returncode,'payload':payload,'head':head,'state':state,'failure':failure}
 log(variant+'.transaction',details)
 if variant=='happy':
  assert r.returncode==0 and payload.get('decision')=='EXECUTE',details
  assert head==payload['dispatch_head'] and git(repo,'rev-parse',head+'^')==f['ready'],details
  second=run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',ROOT/'tools/do_job_preflight.ps1','-RepoPath',repo],repo)
  assert second.returncode!=0 and git(repo,'rev-parse','origin/gpt-dispatch')==head,second.stdout+second.stderr
 else:
  assert r.returncode!=0 and payload.get('decision')=='STOP',details
  if variant in {'main','cleanup','outer_final_transient'}:
   assert 'executor_status: INTERRUPTED' in state and failure['interruption']['outcome']=='VERIFIED_INTERRUPTED',details
   assert failure['interruption']['dispatch_head']==head and git(repo,'rev-parse',head+'^')==failure['expected_running_head'],details
   assert f'running_input_blob: {f["blob"]}' in state and f'running_main_base: {f["base"]}' in state and f'executor_thread_id: {THREAD}' in state,details
  elif variant=='prepublication_reject':
   assert head==f['ready'] and 'status: READY' in state and failure.get('interruption',{}).get('outcome')!='VERIFIED_INTERRUPTED',details
  elif variant=='base_after_publish':assert head==f['otherbase'] and 'executor_status: ACTIVE' in state and failure['interruption']['outcome']=='NOT_CONFIRMED',details
  elif variant in {'foreign_after_publish','helper_read_race','helper_worktree_race','helper_push_race','posttransition_ref_race','receipt_race'}:
   assert head==f['foreign'] and 'executor_status: ACTIVE' in state and failure['interruption']['outcome']=='NOT_CONFIRMED',details
  elif variant in {'unreadable','helper_reject','posttransition_unreadable'}:
   assert failure['interruption']['outcome']=='NOT_CONFIRMED',details
   if variant!='posttransition_unreadable':assert 'executor_status: ACTIVE' in state,details
 details['config_unchanged']=sha(repo/'.git/config')==before_config
 assert details['config_unchanged'],details
 return details

def readiness_probes():
 f=fixture('readiness');repo=f['repo'];remote=str(f['remote']);base=f['base'];answers={}
 def assess(**kw):return er.assess(repo,str(repo),remote,base,task_id=TASK,**kw)
 assert assess()['decision']=='PASS';answers['clean']='PASS'
 p=repo/'unknown bytes.txt';write(p,'Every byte must survive\n');before=p.read_bytes();assert assess()['decision']=='STOP';assert p.read_bytes()==before;answers['dirty']='STOP_PRESERVED'
 for name,checkout,target,b in [('missing',str(repo/'absent'),remote,base),('wrong_repo',str(repo),'independent/wrong',base),('wrong_base',str(repo),remote,'0'*40)]:
  try:er.assess(repo,checkout,target,b);raise AssertionError('unexpected pass '+name)
  except ValueError as e:answers[name]=str(e)
 git(repo,'add','unknown bytes.txt');assert assess(phase='handoff')['decision']=='STOP';assert assess(phase='handoff',allowed_staged_paths=['unknown bytes.txt'])['decision']=='PASS';commit(repo,'independent sanctioned staged sentinel')
 old=repo/'old.txt';write(old,'Renamed evidence\n');commit(repo,'rename source');git(repo,'mv','old.txt','new.txt');r=assess(phase='handoff',allowed_staged_paths=['new.txt']);assert r['decision']=='STOP' and any(x['path']=='old.txt' for x in r['paths']);answers['unlisted_rename_source']=r;commit(repo,'rename fixture')
 backup=repo/'HISTORY/backup/orphan';write(backup/'manifest.json',json.dumps({'task_id':TASK}));write(backup/'raw.txt','Orphan must remain\n');r=assess(phase='handoff');assert any(x['classification']=='TASK_OWNED_ORPHAN_BACKUP' for x in r['paths']);commit(repo,'committed backup is lawful');assert assess(phase='handoff')['decision']=='PASS';answers['backup']=r
 write(repo/'tools/.runtime/codex/sentinel','managed runtime remains\n');assert assess(phase='handoff')['decision']=='PASS'
 write(repo/'TEMPORARY/unknown','must survive\n');assert assess(phase='handoff')['decision']=='STOP';answers['unmanaged_TEMPORARY']='STOP'
 assert p.read_bytes()==before
 return answers

def relocation_probes():
 home=OUT/'relocation';root=home/'repo';source=root/'HISTORY/backup/source';write(source/'A.txt','unique source bytes\n');write(source/'child/B.txt','second preserved byte sequence\n');write(root/'CENTRAL/owner.md','Canonical owner\n');external=home/'external';dest=external/'destination';rollback=external/'rollback';shutil.copytree(source,dest);shutil.copytree(source,rollback)
 row={'row_id':'s1','task_id':TASK,'source':str(source),'source_root':str(source.parent),'external_root':str(external),'destination':str(dest),'rollback':str(rollback),'canonical_owner':'CENTRAL/owner.md','provenance':'KNOWN','unique_evidence':'PRESERVED','source_class':'ABORTED_OR_PRELOCK','reference_owners':['CENTRAL/owner.md'],'reference_inventory':rv.current_reference_inventory(root),'inventory':rv.inventory(source)}
 auth=home/'approval.json'
 def v(rows):
  write(auth,json.dumps({'task_id':TASK,'approval':'EXPLICIT_USER_APPROVAL','rows':rows}));return rv.validate_rows(root,rows,auth,sha(auth),TASK,phase='verify')
 answers={'safe':v([row])};assert answers['safe'][0]['decision']=='VALIDATED'
 variants=['unknown','bad_task','incomplete_refs','stale_refs','inside_checkout','inventory_missing','inventory_extra','inventory_size','inventory_hash','different_source']
 for name in variants:
  x=copy.deepcopy(row);x['row_id']='negative-'+name
  if name=='unknown':x['provenance']='UNKNOWN'
  if name=='bad_task':x['task_id']='OTHER'
  if name=='incomplete_refs':x['reference_owners']=[]
  if name=='stale_refs':x['reference_inventory'][0]['sha256']='0'*64
  if name=='inside_checkout':x['external_root']=str(home);x['destination']=str(root/'destination')
  if name=='inventory_missing':x['inventory']=x['inventory'][:1]
  if name=='inventory_extra':x['inventory'].append({'path':'extra','bytes':1,'sha256':'0'*64})
  if name=='inventory_size':x['inventory'][0]['bytes']+=1
  if name=='inventory_hash':x['inventory'][0]['sha256']='0'*64
  if name=='different_source':x['source']=str(source.parent/'different')
  r=v([x,row]);assert r[0]['decision']=='STOP_ROW' and r[1]['decision']=='VALIDATED',r;answers[name]=r[0]
 # live reference with freshly complete reference inventory is still unsafe.
 write(root/'CENTRAL/owner.md',str(source));x=copy.deepcopy(row);x['reference_inventory']=rv.current_reference_inventory(root);r=v([x]);assert r[0]['reason']=='UNIQUE_LIVE_REFERENCE',r;answers['live_reference']=r[0];write(root/'CENTRAL/owner.md','Canonical owner\n')
 (dest/'A.txt').write_bytes(b'tampered');r=v([row]);assert r[0]['reason']=='DESTINATION_INVENTORY_MISMATCH',r;answers['destination_tamper']=r[0];shutil.copyfile(source/'A.txt',dest/'A.txt')
 (rollback/'A.txt').write_bytes(b'rollback wrong');r=v([row]);assert r[0]['reason']=='ROLLBACK_INVENTORY_MISMATCH',r;answers['rollback_tamper']=r[0];shutil.copyfile(source/'A.txt',rollback/'A.txt')
 # Source absent via rename, preserving all original bytes outside governed source.
 source.rename(home/'preserved-original-source');proof=external/'premove.json';proofdata={'task_id':TASK,'source':str(source).upper().replace('\\','/'),'inventory':row['inventory'],'observation':'PRE_MOVE_SOURCE_INVENTORY'};write(proof,json.dumps(proofdata));row['source_inventory_reference']={'path':str(proof),'sha256':sha(proof)}
 r=v([row]);assert r[0]['decision']=='VALIDATED',r;answers['windows_case_separator_absent_source']=r[0]
 for name,delta in [('proof_task',{'task_id':'OTHER'}),('proof_source',{'source':str(source.parent/'different')}),('proof_inventory',{'inventory':[]})]:
  write(proof,json.dumps({**proofdata,**delta}));x=copy.deepcopy(row);x['source_inventory_reference']['sha256']=sha(proof);r=v([x]);assert r[0]['reason']=='SOURCE_PROOF_IDENTITY_MISMATCH',r;answers[name]=r[0]
 write(proof,json.dumps(proofdata));x=copy.deepcopy(row);x['source_inventory_reference']['sha256']='0'*64;r=v([x]);assert r[0]['reason']=='SOURCE_PROOF_HASH_MISMATCH',r;answers['proof_hash']=r[0]
 # Real directory junction, no privilege or service change.
 junction=home/'junction';rr=run(['cmd','/c','mklink','/J',str(junction),str(external)])
 answers['junction_command']={'returncode':rr.returncode,'stdout':rr.stdout,'stderr':rr.stderr}
 if rr.returncode==0:
  x=copy.deepcopy(row);x['external_root']=str(junction);x['destination']=str(junction/'destination');x['rollback']=str(junction/'rollback');r=v([x]);assert r[0]['reason']=='REPARSE_PATH',r;answers['junction']=r[0]
 else:answers['junction']={'disposition':'NOT_IMPLEMENTED','reason':'empirical junction creation unavailable'}
 # Genuine PurePosixPath class, pure semantic check only, no fake Linux activation.
 assert PurePosixPath('/repo/Source')!=PurePosixPath('/repo/source');assert not PurePosixPath('/repo/Source').is_relative_to(PurePosixPath('/repo/source'));answers['posix_semantics']={'case_distinct':True,'empirical_posix_host':'UNAVAILABLE: WSL has no distribution','capability':'HOLD'}
 assert all(r['movement_authorized'] is False for r in answers['safe'])
 return answers

def host_probes():
 home=OUT/'host';home.mkdir();path=home/'rollout.jsonl'
 state={'task_id':TASK,'expected_task_id':TASK,'status':'RUNNING','executor_status':'INTERRUPTED','executor_thread_id':THREAD,'expected_turn_id':'review-turn','execution_checkout':str(home),'expected_base_commit':'b'*40,'expected_input_hash':'a'*40,'runtime_model':'gpt-6.1-sol','runtime_reasoning_effort':'xhigh','approval_policy':'never','sandbox_type':'danger-full-access','queue_message_id':'receipt'}
 runtime={'turn_id':'review-turn','model':'gpt-6.1-sol','effort':'xhigh','cwd':str(home),'approval_policy':'never','sandbox_policy':{'type':'danger-full-access'}}
 native={'thread':{'id':THREAD},'turns':[{'id':'review-turn','status':'inProgress','items':[{'type':'userMessage','id':'receipt','content':[{'text':'Continue '+TASK}]},{'type':'commandExecution','status':'completed','exitCode':0,'cwd':str(home)}]}]}
 control={'task_id':TASK,'base_commit':'b'*40,'input_hash':'a'*40,'thread_id':THREAD,'status':'RUNNING','recorded_input':'a'*40}
 def roll():write(path,'\n'.join(json.dumps(x) for x in [{'type':'session_meta','payload':{'id':THREAD}},{'type':'event_msg','payload':{'type':'task_started','turn_id':'review-turn'}},{'type':'turn_context','payload':runtime},{'type':'response_item','payload':{'type':'function_call','name':'independent_local_tool'}}])+'\n')
 roll();obs=he.capture_observation(state,lambda _:copy.deepcopy(native),path,read_control=lambda:copy.deepcopy(control));answers={'synthetic_valid':he.verify_execution(state,obs),'active_second_writer':he.plan_delivery(state,obs)}
 assert answers['synthetic_valid']['decision']=='PASS' and answers['active_second_writer']['action']=='REJECT_CONFLICT'
 for name,target,key,val in [('wrong_uuid',native['thread'],'id','OTHER'),('stale_turn',native['turns'][0],'id','old'),('unconsumed',native['turns'][0]['items'][0],'id','not-consumed'),('wrong_prompt',native['turns'][0]['items'][0]['content'][0],'text',TASK+'_suffix'),('failed_tool',native['turns'][0]['items'][1],'exitCode',1),('wrong_task',control,'task_id','OTHER'),('wrong_input',control,'input_hash','0'*40),('wrong_base',control,'base_commit','0'*40),('wrong_control',control,'status','READY'),('wrong_model',runtime,'model','gpt-6-astra'),('wrong_effort',runtime,'effort','high')]:
  save=target[key];target[key]=val;roll();r=he.verify_execution(state,obs);assert r['decision']=='HOLD' and not r['execution_claim_allowed'],r;answers[name]=r;target[key]=save;roll()
 native['turns'][0]['status']='completed';r=he.plan_delivery(state,obs);assert r['action']=='HOLD' and not r['launch_new_writer'];answers['idle_released']=r
 for fake in [{'source':'SUPPORTED_HOST_READ','host_fresh':True,'control_fresh':True,'writer_state':'RELEASED'},{'recovery_verified':True}]:
  r=he.verify_execution(state,fake);assert r['decision']=='HOLD';answers['caller_supplied_'+str(len(answers))]=r
 answers['capability']='HOLD: synthetic adapters test validation only; installed host cannot securely prove idle/released ownership'
 return answers

if __name__=='__main__':
 source_paths=['tools/do_job_preflight.ps1','tools/set_executor_status.ps1','tools/execution_readiness.py','tools/relocation_validation.py','tools/host_execution_evidence.py','tools/job_controller.py','tools/finalize_dispatch.ps1','tools/validate_terminal_evidence.ps1','tools/validate_dispatch_content.ps1','CENTRAL/WORKSPACE_POLICY.md','.github/workflows/governance.yml','tests/test_preflight_owned_interruption.py','tests/test_execution_recovery_guards.py','tests/test_host_execution_evidence.py','tests/test_relocation_validation.py']
 log('reviewed_source',{p:{'sha256':sha(ROOT/p),'git_blob':git(ROOT,'hash-object',p)} for p in source_paths})
 for variant in ['happy','main','cleanup','outer_final_transient','prepublication_reject','foreign_after_publish','base_after_publish','unreadable','helper_read_race','helper_worktree_race','helper_push_race','helper_reject','posttransition_ref_race','posttransition_unreadable','receipt_race']:
  check(variant,5,lambda v=variant:lifecycle(v))
 check('readiness_independent',1,readiness_probes)
 check('relocation_independent',3,relocation_probes)
 check('host_independent',6,host_probes)
 print(json.dumps({'passed':sum(x['disposition']=='PASS' for x in RESULTS),'failed':sum(x['disposition']=='FAIL' for x in RESULTS)}),flush=True)
