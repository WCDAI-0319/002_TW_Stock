import os,json,subprocess
from pathlib import Path
root=Path(r'C:\Users\User\Desktop\OPEN_AI\TW_Stock');out=Path(__file__).resolve().parent
cmd=['python','-m','unittest','tests.test_execution_recovery_guards','tests.test_host_execution_evidence','tests.test_relocation_validation','tests.test_preflight_owned_interruption']
r=subprocess.run(cmd,cwd=root,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),capture_output=True,text=True,encoding='utf-8',errors='replace')
(out/'permanent-tests.txt').write_text('COMMAND '+repr(cmd)+'\nRETURN '+str(r.returncode)+'\nSTDOUT\n'+r.stdout+'\nSTDERR\n'+r.stderr,encoding='utf-8');print(json.dumps({'command':cmd,'returncode':r.returncode,'tail':r.stderr[-2000:]}))
