import sys
sys.dont_write_bytecode=True
import independent_review as original
from pathlib import Path
p=Path(__file__).resolve().parent/'independent_review.py';s=p.read_text(encoding='utf-8')
s=s.replace('$args[0] -eq "-C" -and $args[2] -eq "push"','$args[0] -eq "-C" -and ($args -contains "push")')
s=s.replace('"posttransition_unreadable"))','"posttransition_unreadable","helper_push_ready_rollback","original_hook_positive","original_hook_reject","original_hook_after_advertise_ancestor","original_hook_after_advertise_foreign"))')
needle=" ' $reviewOut=& $taskNativeGit @args; $reviewCode=$LASTEXITCODE',"
addition=" f' if ($reviewVariant -eq \"helper_push_ready_rollback\" -and $global:reviewPush -eq 1 -and $args[0] -eq \"-C\" -and ($args -contains \"push\")) {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f[\"ready\"])} | Out-Null; & $taskNativeGit fetch origin gpt-dispatch | Out-Null }}',\n"
assert needle in s;s=s.replace(needle,addition+needle)
needle2=" f'   if ($reviewVariant -eq \"helper_reject\")"
pos=s.index(needle2)
insert="   f'   if ($reviewVariant -like \"original_hook_*\") {{ [System.IO.File]::WriteAllText({q(repo/\".git/hooks/pre-push\")}, {q(original_hook_text)} ) }}',\n"
s=s[:pos]+insert+s[pos:]
needle3=" script=repo/'tools/.runtime/reviewer.ps1'"
code=" original_hook_text='#!/bin/sh\\ncat > '+sq(repo.parent/'original.stdin')+'\\nprintf \\\"%s\\\\n\\\" \\\"$@\\\" > '+sq(repo.parent/'original.args')+'\\n'\n if variant=='original_hook_reject':original_hook_text+='exit 61\\n'\n elif variant in {'original_hook_after_advertise_ancestor','original_hook_after_advertise_foreign'}:original_hook_text+='git --git-dir '+sq(remote)+' update-ref refs/heads/gpt-dispatch '+sq(f['ready'] if variant.endswith('ancestor') else f['foreign'])+' || exit 62\\nexit 0\\n'\n else:original_hook_text+='exit 0\\n'\n before_config=sha(repo/'.git/config')\n"
s=s.replace(needle3,code+needle3)
s=s.replace("def q(v):return", "def sq(v):return \"'\"+str(v).replace('\\\\','/').replace(\"'\",\"'\\\"'\\\"'\")+\"'\"\ndef q(v):return")
s=s.replace("return details\n\ndef readiness_probes", "details['config_unchanged']=sha(repo/'.git/config')==before_config\n assert details['config_unchanged'],details\n return details\n\ndef readiness_probes")
p2=p.parent/'shipping_guard_review_module.py';p2.write_text(s,encoding='utf-8')
import shipping_guard_review_module as m
m.OUT=m.OUT/'shipping-guard-final';m.OUT.mkdir()
def extra(v):
 d=m.lifecycle(v);state=d['state'];outcome=d['failure'].get('interruption',{}).get('outcome')
 if v=='original_hook_positive':assert 'executor_status: INTERRUPTED' in state and outcome=='VERIFIED_INTERRUPTED',d
 elif v=='original_hook_reject':assert 'executor_status: ACTIVE' in state and outcome=='NOT_CONFIRMED',d
 elif v.endswith('ancestor') or v=='helper_push_ready_rollback':assert d['head']==d['ready'] and outcome=='NOT_CONFIRMED',d
 elif v.endswith('foreign'):assert d['head']==d['foreign'] and 'executor_status: ACTIVE' in state and outcome=='NOT_CONFIRMED',d
 hook=Path(d['repo'])/'.git/hooks/pre-push'
 if v.startswith('original_hook_'):
  d['original_hook_sha256']=m.sha(hook);d['original_stdin']=(Path(d['repo']).parent/'original.stdin').read_text();d['original_args']=(Path(d['repo']).parent/'original.args').read_text();assert d['original_args'].splitlines()==['origin',d['remote']],d
 return d
for v in ['happy','main','cleanup','outer_final_transient','prepublication_reject','foreign_after_publish','base_after_publish','unreadable','helper_read_race','helper_worktree_race','helper_push_race','helper_reject','posttransition_ref_race','posttransition_unreadable','receipt_race','helper_push_ready_rollback','original_hook_positive','original_hook_reject','original_hook_after_advertise_ancestor','original_hook_after_advertise_foreign']:
 m.check(v,5,lambda v=v:extra(v) if v in ['helper_push_ready_rollback','original_hook_positive','original_hook_reject','original_hook_after_advertise_ancestor','original_hook_after_advertise_foreign'] else m.lifecycle(v))
