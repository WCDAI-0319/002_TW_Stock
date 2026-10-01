import sys
sys.dont_write_bytecode=True
from pathlib import Path
import shipping_guard_review_module as original
p=Path(__file__).resolve().parent/'shipping_guard_review_module.py';s=p.read_text(encoding='utf-8');needle=" ' $reviewOut=& $taskNativeGit @args; $reviewCode=$LASTEXITCODE',"
insert=" f' if ($reviewVariant -eq \"acquisition_ancestor_race\" -and $global:reviewPush -eq 0 -and $args[0] -eq \"-C\" -and ($args -contains \"push\")) {{ & $taskNativeGit --git-dir {q(remote)} update-ref refs/heads/gpt-dispatch {q(f[\"base\"])} | Out-Null; & $taskNativeGit fetch origin gpt-dispatch | Out-Null }}',\n"
assert needle in s;s=s.replace(needle,insert+needle);p2=p.parent/'acquisition_race_module.py';p2.write_text(s,encoding='utf-8')
import acquisition_race_module as m
m.OUT=m.OUT/'structural-acquisition-hold';m.OUT.mkdir()
m.check('acquisition_ancestor_race',5,lambda:m.lifecycle('acquisition_ancestor_race'))
