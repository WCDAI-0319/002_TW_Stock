import sys
sys.dont_write_bytecode=True
import shipping_guard_review_module as m
from pathlib import Path
m.OUT=m.OUT/'cas-rerun';m.OUT.mkdir();old=m.fixture;m.fixture=lambda name:old('ha' if name.endswith('ancestor') else 'hf')
def probe(v):
 d=m.lifecycle(v);assert d['head']==d['ready' if v.endswith('ancestor') else 'foreign'],d;assert d['failure']['interruption']['outcome']=='NOT_CONFIRMED',d
 p=Path(d['repo']).parent;d['original_stdin']=(p/'original.stdin').read_text();d['original_args']=(p/'original.args').read_text();assert d['original_args'].splitlines()==['origin',d['remote']],d
 return d
for v in ['original_hook_after_advertise_ancestor','original_hook_after_advertise_foreign']:m.check(v,5,lambda v=v:probe(v))
