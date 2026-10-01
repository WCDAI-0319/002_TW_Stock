import sys
sys.dont_write_bytecode=True
import independent_review as m
from pathlib import Path
import json,shutil
m.OUT=m.OUT/'supplemental';m.OUT.mkdir()
def terminal_orphan():
 f=m.fixture('terminal');repo=f['repo']
 for n in ['finalize_dispatch.ps1','validate_terminal_evidence.ps1','execution_readiness.py']:shutil.copyfile(m.ROOT/'tools'/n,repo/'tools'/n)
 m.write(repo/'RESULTS/review-terminal.md',m.TASK+' COMPLETE\n')
 m.commit(repo,'fixture terminal owners and evidence')
 m.git(repo,'push','origin','main')
 m.write(repo/'tools/.runtime/codex/CODEX_INPUT.md',m.git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md'))
 p=repo/'HISTORY/backup/orphan/unique.bin';m.write(p,'Orphan preserved bytes\n');before=p.read_bytes();head=m.git(repo,'rev-parse','HEAD');remote=m.git(repo,'rev-parse','origin/gpt-dispatch')
 cmd=['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',repo/'tools/finalize_dispatch.ps1','-TaskId',m.TASK,'-Status','COMPLETE','-Evidence','RESULTS/review-terminal.md','-InputBlob',f['blob']]
 r=m.run(cmd,repo);m.write(m.OUT/'terminal-orphan.stdout.txt',r.stdout);m.write(m.OUT/'terminal-orphan.stderr.txt',r.stderr)
 assert r.returncode!=0 and 'handoff_readiness' in r.stdout+r.stderr and p.read_bytes()==before and m.git(repo,'rev-parse','HEAD')==head and m.git(repo,'rev-parse','origin/gpt-dispatch')==remote,r.stdout+r.stderr
 return {'code':r.returncode,'reason':'handoff_readiness','bytes_preserved':True,'main_and_dispatch_unchanged':True,'source_copy_hashes':{n:m.sha(repo/'tools'/n) for n in ['finalize_dispatch.ps1','validate_terminal_evidence.ps1','execution_readiness.py']}}
def activity_continue():
 f=m.fixture('activity');repo=f['repo']
 r=m.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',m.ROOT/'tools/do_job_preflight.ps1','-RepoPath',repo],repo);assert r.returncode==0,r.stdout+r.stderr
 running=m.git(repo,'rev-parse','origin/gpt-dispatch');answers={}
 for action in ['INTERRUPT','CONTINUE']:
  before=m.git(repo,'rev-parse','origin/gpt-dispatch');script=repo/('tools/.runtime/'+action+'.ps1')
  m.write(script,f"$r = & {m.q(m.ROOT/'tools/set_executor_status.ps1')} -Action {action} -TaskId {m.q(m.TASK)} -InputBlob {m.q(f['blob'])} -Reason 'Reviewer fixture external result unavailable' -RepoPath {m.q(repo)} -ExpectedDispatchHead {m.q(before)} -ExpectedThreadId {m.q(m.THREAD)} -ExpectedMainBase {m.q(f['base'])} -PassThru\n$r | Where-Object {{$_.verified -eq $true}} | ConvertTo-Json -Compress\nexit $LASTEXITCODE\n")
  rr=m.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',script],repo);m.write(m.OUT/(action+'.stdout.txt'),rr.stdout);m.write(m.OUT/(action+'.stderr.txt'),rr.stderr);assert rr.returncode==0,rr.stdout+rr.stderr
  receipt=json.loads([s for s in rr.stdout.splitlines() if s.startswith('{')][-1]);head=m.git(repo,'rev-parse','origin/gpt-dispatch');state=m.git(repo,'show','origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md');expected='INTERRUPTED' if action=='INTERRUPT' else 'ACTIVE'
  assert receipt['verified'] and receipt['dispatch_head']==head and receipt['executor_status']==expected and m.git(repo,'rev-parse',head+'^')==before and f'executor_status: {expected}' in state and f'running_main_base: {f["base"]}' in state and f'running_input_blob: {f["blob"]}' in state,receipt
  answers[action]={'head':head,'parent':before,'receipt':receipt,'state':state}
 answers['no_second_preflight']=True;answers['initial_running']=running
 return answers
m.check('terminal_orphan_integration',2,terminal_orphan)
m.check('same_lock_wait_continue',7,activity_continue)
