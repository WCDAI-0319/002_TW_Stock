import sys
sys.dont_write_bytecode=True
import independent_review as m
from pathlib import Path
import json
m.OUT=m.OUT/'native-prepush-cas';m.OUT.mkdir()
f=m.fixture('prepush');repo=f['repo'];remote=f['remote'];expected=f['ready'];new=f['otherbase'];ref='refs/heads/gpt-dispatch';rows=[]
def sq(v):return "'"+str(v).replace('\\','/').replace("'","'\"'\"'")+"'"
def setref(v):m.git(repo,'--git-dir',str(remote),'update-ref',ref,v)
def current():return m.git(repo,'--git-dir',str(remote),'rev-parse',ref)
def experiment(name,old,configured=False,original_reject=False,after_hook_race=False):
 setref(old);home=m.OUT/name;home.mkdir();guard=home/'guard';guard.mkdir();original_dir=home/'configured-original' if configured else repo/'.git/hooks';original_dir.mkdir(exist_ok=True);original=original_dir/'pre-push';original_stdin=home/'original.stdin';original_args=home/'original.args'
 original_text='#!/bin/sh\ncat > '+sq(original_stdin)+'\nprintf "%s\\n" "$@" > '+sq(original_args)+'\n'
 if original_reject:original_text+='exit 61\n'
 elif after_hook_race:original_text+='git --git-dir '+sq(remote)+' update-ref '+sq(ref)+' '+sq(f['base'])+' || exit 62\nexit 0\n'
 else:original_text+='exit 0\n'
 m.write(original,original_text)
 if configured:m.git(repo,'config','core.hooksPath',str(original_dir))
 else:m.run(['git','-C',str(repo),'config','--unset','core.hooksPath'])
 # Observe actual configured/default hook before temporary per-command override.
 observed=m.git(repo,'rev-parse','--git-path','hooks/pre-push');observed_path=Path(observed) if Path(observed).is_absolute() else repo/observed;assert observed_path.resolve()==original.resolve(),(observed,original)
 advertised=home/'advertised.stdin'
 text='#!/bin/sh\ncat > '+sq(advertised)+' || exit 71\ncount=0\nwhile read local_ref local_oid remote_ref remote_oid extra; do\n count=$((count+1))\n [ "$local_oid" = '+sq(new)+' ] && [ "$remote_ref" = '+sq(ref)+' ] && [ "$remote_oid" = '+sq(expected)+' ] && [ -z "$extra" ] || exit 72\ndone < '+sq(advertised)+'\n[ "$count" = 1 ] || exit 73\n'+sq(original)+' "$@" < '+sq(advertised)+'\nexit $?\n'
 m.write(guard/'pre-push',text);cmd=['git','-C',str(repo),'-c','core.hooksPath='+str(guard),'push','origin',new+':'+ref];r=m.run(cmd);after=current();record={'probe':name,'command':cmd,'returncode':r.returncode,'before':old,'after':after,'advertised_stdin':advertised.read_text() if advertised.exists() else None,'original_stdin':original_stdin.read_text() if original_stdin.exists() else None,'original_args':original_args.read_text() if original_args.exists() else None,'stdout':r.stdout,'stderr':r.stderr,'original_hook_sha256':m.sha(original),'config_after':m.run(['git','-C',str(repo),'config','--get','core.hooksPath']).stdout.strip()};m.log(name,record);rows.append(record);print(json.dumps({k:record[k] for k in ['probe','returncode','before','after']}),flush=True)
 if name.startswith('success'):
  assert r.returncode==0 and after==new,record
  assert record['original_stdin']==record['advertised_stdin'],record
  assert record['original_args'].splitlines()==['origin',str(remote).replace('\\','/')],record
 else:
  assert r.returncode!=0,record
  assert after==(f['base'] if after_hook_race else old),record
  if original_reject or after_hook_race:assert record['original_stdin']==record['advertised_stdin'],record
 return record
experiment('success_default_original_hook',expected)
experiment('success_configured_original_hook',expected,configured=True)
experiment('ancestor_before_advertisement',f['base'])
experiment('foreign_active_before_advertisement',f['foreign'])
experiment('original_hook_rejection',expected,configured=True,original_reject=True)
experiment('server_race_after_hook',expected,configured=True,after_hook_race=True)
# Ordinary push rejects nonfastforward independently of hook authority; changing the
# local exact-OID binding cannot authorize it.
setref(expected);cmd=['git','-C',str(repo),'push','origin',f['newmain']+':'+ref];r=m.run(cmd);assert r.returncode!=0 and current()==expected;m.log('ordinary_matching_nonff',{'command':cmd,'returncode':r.returncode,'before':expected,'after':current(),'stdout':r.stdout,'stderr':r.stderr})
m.log('prepush-cas-assessment',{'status':'PASS_SUPPORTED_CAPABILITY','rows':rows,'native_version':m.git(repo,'--version'),'exact_advertisement_check':True,'server_cas_after_hook':True,'ordinary_nonforce_nonff_rejection':True,'literal_new_commit_oid':new,'no_lease_no_force_no_verify_no_persistent_override':True,'original_hook_chained_identical_stdin_args':True})
