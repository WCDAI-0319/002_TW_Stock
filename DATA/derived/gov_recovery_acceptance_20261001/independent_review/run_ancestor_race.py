import sys
sys.dont_write_bytecode=True
from pathlib import Path
import independent_review as m
# Reviewer-only source derivation adds an ancestor-ref race, preserving previous script.
p=Path(__file__).resolve().parent/'independent_review.py';s=p.read_text(encoding='utf-8')
s=s.replace('"posttransition_unreadable"))','"posttransition_unreadable","helper_push_ready_rollback"))')
needle=" ' $reviewOut=& $taskNativeGit @args; $reviewCode=$LASTEXITCODE',"
addition=" f' if ($reviewVariant -eq \"helper_push_ready_rollback\" -and $global:reviewPush -eq 1 -and $args[0] -eq \"-C\" -and $args[2] -eq \"push\") {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f[\"ready\"])} | Out-Null; & $taskNativeGit fetch origin gpt-dispatch | Out-Null }}',\n"
assert needle in s;s=s.replace(needle,addition+needle)
q=p.parent/'ancestor_race_module.py';q.write_text(s,encoding='utf-8')
import ancestor_race_module as a
a.OUT=a.OUT/'ancestor-race';a.OUT.mkdir()
def probe():
 d=a.lifecycle('helper_push_ready_rollback')
 assert d['head']==d['ready'],'CHANGED ANCESTOR REF OVERWRITTEN: '+str({'expected_preserved':d['ready'],'actual':d['head'],'interruption':d['failure'].get('interruption')})
 return d
a.check('ancestor_ready_ref_must_survive',5,probe)
