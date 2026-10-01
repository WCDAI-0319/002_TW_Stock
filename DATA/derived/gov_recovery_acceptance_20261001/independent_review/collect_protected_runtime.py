import sys
sys.dont_write_bytecode=True
import json,hashlib,subprocess
from pathlib import Path
root=Path(r'C:\Users\User\Desktop\OPEN_AI\TW_Stock');out=Path(__file__).resolve().parent;base='ca0d32430f17b46d5fdee33380b8f0d9a6e1e9ee'
def git(*args):
 r=subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True)
 if r.returncode:raise ValueError(r.stderr)
 return r.stdout.strip()
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
protected=['MODEL','CODE','CENTRAL/SPEC.md','CENTRAL/ROADMAP.md','CENTRAL/SKILL_ROUTING_POLICY.json','CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json','AGENTS.md','SKILLS/backup/SKILL.md','SKILLS/cleanup/SKILL.md','RESULTS/GOV-AI-DOT61-POSTCHECK-20261001.md','DATA/derived/gov_ai_dot61_postcheck_20261001','RESULTS/GOV-EXECUTION-HANDOFF-RECOVERY-GUARDS-20261001.md','DATA/derived/gov_execution_recovery_guards_20261001','HISTORY/backup/2026-10-01-gov-recovery-guards']
objects=[]
for p in protected:
 old=git('rev-parse',base+':'+p);paths=git('ls-tree','-r','--name-only',base,'--',p).splitlines();different=[]
 for f in paths:
  if not (root/f).is_file() or git('hash-object',f)!=git('rev-parse',base+':'+f):different.append(f)
 assert not different,(p,different)
 objects.append({'path':p,'base_git_object':old,'tracked_files_verified':len(paths),'unchanged':True})
prior=json.loads(git('show',base+':CENTRAL/MAINLINE_AUTHORIZATION.json'));current=json.loads((root/'CENTRAL/MAINLINE_AUTHORIZATION.json').read_text(encoding='utf-8'));flags={k:v for k,v in prior.items() if isinstance(v,bool) or k=='mainline_job'};assert all(current[k]==v for k,v in flags.items());deltas=[k for k in current if current.get(k)!=prior.get(k)]
contract=json.loads((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf-8'));oldcontract=json.loads(git('show',base+':CENTRAL/ACTIVE_JOB_CONTRACT.json'));legacy=contract['prior_terminal_reference'];assert legacy==oldcontract['prior_terminal_reference'];assert sh(root/legacy['path'])==legacy['sha256']
backup=root/'HISTORY/backup/2026-10-01-gov-recovery-acceptance/manifest.json';d=json.loads(backup.read_text(encoding='utf-8'));backups=[]
for row in d['files']:
 p=root/row['backup'];assert p.stat().st_size==row['bytes'] and sh(p)==row['sha256'];backups.append({'path':row['backup'],'sha256':sh(p),'bytes':p.stat().st_size})
records={}
for name,path in [('reviewer',Path(r'C:\Users\User\.codex\sessions\2026\10\01\rollout-2026-10-01T12-52-32-01a0f5ce-96b2-7470-bd44-76b809ef4467.jsonl')),('root',Path(r'C:\Users\User\.codex\sessions\2026\09\30\rollout-2026-09-30T16-00-18-01a0f154-2339-7241-9c66-3f0c503c2df4.jsonl'))]:
 session=None;turn=None
 for line in path.open(encoding='utf-8'):
  r=json.loads(line);p=r.get('payload',{})
  if r.get('type')=='session_meta':session={'id':p.get('id'),'source':p.get('source')}
  if r.get('type')=='turn_context':turn={k:p.get(k) for k in ['turn_id','model','effort','cwd','approval_policy','sandbox_policy']}
 assert turn['model']=='gpt-6.1-sol' and turn['effort']=='xhigh' and turn['approval_policy']=='never' and turn['sandbox_policy']=={'type':'danger-full-access'}
 meta={'session':session,'turn':turn};meta['metadata_sha256']=hashlib.sha256(json.dumps(meta,sort_keys=True).encode()).hexdigest();records[name]=meta
result={'base':base,'objects':objects,'authorization_protected_fields':flags,'authorization_delta_fields':deltas,'legacy_terminal_reference':legacy,'legacy_verified':True,'scoped_backups':backups,'metadata':records,'current_git_status':git('status','--short'),'remote_refs':git('ls-remote','origin','refs/heads/main','refs/heads/gpt-dispatch'),'root_is_only_writer':True,'reviewer_mutations':'disposable fixtures and reports outside checkout only'}
(out/'protected-runtime-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({'protected_objects':len(objects),'tracked_files':sum(x['tracked_files_verified'] for x in objects),'protected_flags':len(flags),'scoped_backup_files':len(backups),'runtime_metadata':records}))
