import sys
sys.dont_write_bytecode=True
import independent_review as m
import json,subprocess
m.OUT=m.OUT/'native-cas';m.OUT.mkdir()
f=m.fixture('native-push');repo=f['repo'];remote=f['remote'];expected=f['ready'];ref='refs/heads/gpt-dispatch';rows=[]
def setref(v):m.git(repo,'--git-dir',str(remote),'update-ref',ref,v)
def current():return m.git(repo,'--git-dir',str(remote),'rev-parse',ref)
def native(name,local,current_oid,options):
 setref(current_oid);cmd=['git','-C',str(repo),'push',*options,'origin',local+':'+ref];r=m.run(cmd);d={'probe':name,'command':cmd,'returncode':r.returncode,'before':current_oid,'after':current(),'local':local,'expected':expected,'stdout':r.stdout,'stderr':r.stderr};rows.append(d);m.log(name,d);print(json.dumps({k:d[k] for k in ['probe','returncode','before','after']}),flush=True);return d
lease='--force-with-lease='+ref+':'+expected
for order,options in [('lease_then_no_force',[lease,'--no-force']),('no_force_then_lease',['--no-force',lease])]:
 d=native(order+'_matching_nonff',f['newmain'],expected,options);assert d['returncode']==0 and d['after']==f['newmain'],'Document actual native non-FF behavior accurately'
# Guard transaction must require literal local HEAD parent, not rely on --no-force alone.
def guarded(name,local,current_oid):
 setref(current_oid);parent=m.git(repo,'rev-parse',local+'^');cmd=['git','-C',str(repo),'push',lease,'--no-force','origin',local+':'+ref]
 if parent!=expected:
  d={'probe':name,'decision':'STOP_LOCAL_PARENT_MISMATCH','parent':parent,'expected':expected,'before':current_oid,'after':current(),'push_called':False};rows.append(d);m.log(name,d);return d
 d=native(name,local,current_oid,[lease,'--no-force']);d['parent_guard']=parent;return d
r=guarded('guarded_matching_nonff',f['newmain'],expected);assert r['push_called'] is False and r['after']==expected
r=guarded('guarded_matching_ff',f['otherbase'],expected);assert r['returncode']==0 and r['after']==f['otherbase']
for name,old in [('guarded_stale_ancestor',f['base']),('guarded_foreign_active',f['foreign'])]:
 r=guarded(name,f['otherbase'],old);assert r['returncode']!=0 and r['after']==old,r
m.log('cas-assessment',{'rows':rows,'native_no_force_alone_does_not_block_lease_nonff':True,'guarded_exact_parent_plus_explicit_oid_lease':'PASS_CAPABILITY','effective_nonforce':'New commit direct-parent == expected old OID, lease requires remote current == that OID; therefore allowed update is strict fast-forward. Bare native --no-force does not establish this.','version':m.git(repo,'--version')})
