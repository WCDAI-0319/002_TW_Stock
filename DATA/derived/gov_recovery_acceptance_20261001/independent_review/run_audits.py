import os,json,subprocess,sys
from pathlib import Path
root=Path(r'C:\Users\User\Desktop\OPEN_AI\TW_Stock');out=Path(__file__).resolve().parent
commands=[['python','tools/workflow_policy_projection.py','--repo','.'],['python','tools/gov_ai_routing_audit.py','--repo','.'],['python','tools/job_authority.py','--repo','.'],['python','tools/governance_contract_audit.py'],['python','tools/model_version_audit.py','--repo','.','--mode','governance'],['python','tools/model_version_audit.py','--repo','.','--mode','cutover'],['python','tools/model_reference_audit.py','--repo','.','--profile','candidate'],['python','tools/model_reference_ownership_audit.py','--repo','.'],['python','tools/repository_ownership_audit.py'],['python','tools/research_conclusion_regression_audit.py','--repo','.','--base','ca0d32430f17b46d5fdee33380b8f0d9a6e1e9ee'],['git','diff','--check']]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');results=[]
for i,cmd in enumerate(commands):
 r=subprocess.run(cmd,cwd=root,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace');p=out/f'audit-{i:02}.txt';p.write_text('COMMAND '+repr(cmd)+'\nRETURN '+str(r.returncode)+'\nSTDOUT\n'+r.stdout+'\nSTDERR\n'+r.stderr,encoding='utf-8');results.append({'command':cmd,'returncode':r.returncode,'log':p.name,'stdout':r.stdout,'stderr':r.stderr});print(json.dumps({'command':cmd,'returncode':r.returncode}),flush=True)
(out/'audit-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
