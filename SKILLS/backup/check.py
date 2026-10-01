"""Backup Skill's task-scoped raw rollback post-check; never moves evidence."""
import argparse, hashlib, json, subprocess
from pathlib import Path

def local(root,relative):
    if not isinstance(relative,str) or not relative or Path(relative).is_absolute() or '..' in Path(relative).parts or '\\' in relative:
        raise ValueError('backup path must be repo-relative')
    path=(root/relative).resolve()
    if not path.is_relative_to(root.resolve()):raise ValueError('backup path outside repo')
    return path

def verify(root, terminal):
    terminal=json.loads(local(root,terminal).read_text(encoding='utf-8'))
    path=terminal['backup_manifest'];manifest=json.loads(local(root,path).read_text(encoding='utf-8'))
    for key in ('task_id','base_commit'):
        if manifest[key]!=terminal[key]:raise ValueError('backup task/base mismatch')
    if manifest['input_blob']!=terminal['authorized_input_blob']:raise ValueError('backup input mismatch')
    covered={row['source'] for row in manifest['files']}
    for row in manifest['files']:
        local(root,row['source'])
        raw=local(root,row['backup']).read_bytes()
        if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('raw backup mismatch: '+row['source'])
        before=subprocess.check_output(['git','show',terminal['base_commit']+':'+row['source']],cwd=root)
        if raw.replace(b'\r\n',b'\n')!=before.replace(b'\r\n',b'\n'):raise ValueError('base rollback mismatch: '+row['source'])
    paths=subprocess.check_output(['git','diff','--name-only',terminal['base_commit'],'--'],cwd=root,text=True).splitlines()
    folder=str(Path(path).parent).replace('\\','/')+'/'
    for name in paths:
        if name.startswith(folder):continue
        existed=subprocess.run(['git','cat-file','-e',terminal['base_commit']+':'+name],cwd=root,capture_output=True).returncode==0
        if existed and name not in covered:raise ValueError('changed original missing backup: '+name)
    return {'status':'PASS','raw_originals':len(covered),'mutation_performed':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--manifest',required=True);args=parser.parse_args()
    try:print(json.dumps(verify(args.repo.resolve(),args.manifest)))
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as error:print(json.dumps({'status':'FAIL','reason':str(error)}));raise SystemExit(2)
