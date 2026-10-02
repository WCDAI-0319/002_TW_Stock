"""Backup Skill's task-scoped raw rollback post-check; never moves evidence."""
import argparse, hashlib, json, os, re, subprocess
from pathlib import Path

def local(root,relative):
    if not isinstance(relative,str) or not relative or Path(relative).is_absolute() or '..' in Path(relative).parts or '\\' in relative:
        raise ValueError('backup path must be repo-relative')
    path=(root/relative).resolve()
    if not path.is_relative_to(root.resolve()):raise ValueError('backup path outside repo')
    if os.name=='nt' and len(str(path))>=240:path=Path('\\\\?\\'+str(path))
    return path

def load_pair(root, terminal):
    terminal=json.loads(local(root,terminal).read_text(encoding='utf-8'))
    path=terminal['backup_manifest'];manifest=json.loads(local(root,path).read_text(encoding='utf-8'))
    for key in ('task_id','base_commit'):
        if manifest[key]!=terminal[key]:raise ValueError('backup task/base mismatch')
    if manifest['input_blob']!=terminal['authorized_input_blob']:raise ValueError('backup input mismatch')
    return terminal,manifest,path

def restore_base(root, terminal):
    """Explicit recovery of one exact base tree, without its ancestor history."""
    terminal,manifest,path=load_pair(root,terminal)
    archive=manifest.get('base_archive')
    if archive is None:return {'status':'PASS','restored':False,'reason':'NORMAL_EXACT_BASE_FETCH'}
    base=terminal['base_commit']
    if not re.fullmatch('[a-f0-9]{40}',base) or archive.get('history_boundary')!=base:raise ValueError('archive boundary mismatch')
    folder=str(Path(path).parent).replace('\\','/')+'/'
    if bool(archive.get('path'))==bool(archive.get('parts')):raise ValueError('archive needs one path or ordered parts')
    parts=archive.get('parts') or [{'path':archive['path'],'bytes':archive['bytes'],'sha256':archive['sha256']}]
    if len({p['path'] for p in parts})!=len(parts):raise ValueError('duplicate archive part')
    contents=[]
    for part in parts:
        if not part.get('path','').startswith(folder):raise ValueError('archive outside current rollback folder')
        content=local(root,part['path']).read_bytes()
        if len(content)!=part['bytes'] or hashlib.sha256(content).hexdigest()!=part['sha256']:raise ValueError('base archive part hash mismatch')
        contents.append(content)
    raw=b''.join(contents)
    if len(raw)!=archive['bytes'] or hashlib.sha256(raw).hexdigest()!=archive['sha256']:raise ValueError('base archive hash mismatch')
    if not re.fullmatch('[a-f0-9]{40}',archive.get('base_tree','')):raise ValueError('archive tree missing')
    exists=subprocess.run(['git','cat-file','-e',base+'^{commit}'],cwd=root,capture_output=True).returncode==0
    if not exists:
        subprocess.run(['git','index-pack','--stdin'],cwd=root,input=raw,capture_output=True,check=True)
    actual=subprocess.check_output(['git','rev-parse',base+'^{tree}'],cwd=root,text=True).strip()
    if actual!=archive['base_tree']:raise ValueError('restored base archive tree mismatch')
    if not exists:
        # The exact commit/tree bytes survive; ancestor history is deliberately
        # bounded here, as in an ordinary shallow checkout. No ref is updated.
        shallow=Path(subprocess.check_output(['git','rev-parse','--git-path','shallow'],cwd=root,text=True).strip())
        if not shallow.is_absolute():shallow=root/shallow
        boundaries=set(shallow.read_text().splitlines()) if shallow.exists() else set()
        boundaries.add(base);shallow.write_text('\n'.join(sorted(boundaries))+'\n')
        subprocess.run(['git','fsck','--connectivity-only','--no-dangling',base],cwd=root,capture_output=True,check=True)
    return {'status':'PASS','restored':not exists,'base_commit':base,'base_tree':actual,'ref_mutation':False}

def verify(root, terminal):
    terminal,manifest,path=load_pair(root,terminal)
    covered={row['source'] for row in manifest['files']}
    originals={}
    for entry in subprocess.check_output(['git','ls-tree','-r','-z',terminal['base_commit']],cwd=root).split(b'\0'):
        if not entry:continue
        metadata,name=entry.split(b'\t',1);originals[name.decode('utf-8')]=metadata.split()[2].decode('ascii')
    process=subprocess.Popen(['git','cat-file','--batch'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    try:
        for row in manifest['files']:
            local(root,row['source'])
            if row['source'] not in originals:raise ValueError('base rollback source missing')
            process.stdin.write((originals[row['source']]+'\n').encode('ascii'));process.stdin.flush()
            header=process.stdout.readline().decode('ascii').strip().split()
            if len(header)!=3 or header[1]!='blob':raise ValueError('base rollback blob missing: '+row['source'])
            before=process.stdout.read(int(header[2]));process.stdout.read(1)
            if row.get('rollback_mode')=='PINNED_GIT':
                if header[0]!=row.get('git_blob'):raise ValueError('pinned rollback blob mismatch: '+row['source'])
                mode=row.get('raw_representation')
                if mode not in {'GIT_BYTES','LF_TO_CRLF','EOL_LAYOUT'}:raise ValueError('invalid rollback representation')
                if mode=='EOL_LAYOUT':
                    lines=before.replace(b'\r\n',b'\n').splitlines(keepends=True)
                    positions=row.get('crlf_lines')
                    if (not isinstance(positions,list) or any(type(n) is not int or n<0 or n>=len(lines) or not lines[n].endswith(b'\n') for n in positions)
                        or positions!=sorted(set(positions))):raise ValueError('invalid raw EOL layout')
                    selected=set(positions)
                    raw=b''.join(line[:-1]+b'\r\n' if n in selected else line for n,line in enumerate(lines))
                else:raw=before if mode=='GIT_BYTES' else before.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
            elif row.get('rollback_mode','PHYSICAL')=='PHYSICAL':
                raw=local(root,row['backup']).read_bytes()
            else:raise ValueError('invalid rollback mode')
            if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:raise ValueError('raw backup mismatch: '+row['source'])
            if raw.replace(b'\r\n',b'\n')!=before.replace(b'\r\n',b'\n'):raise ValueError('base rollback mismatch: '+row['source'])
    finally:
        process.stdin.close();process.stdout.close();process.wait()
    paths=subprocess.check_output(['git','diff','--name-only',terminal['base_commit'],'--'],cwd=root,text=True).splitlines()
    folder=str(Path(path).parent).replace('\\','/')+'/'
    for name in paths:
        if name.startswith(folder):continue
        existed=name in originals
        if existed and name not in covered:raise ValueError('changed original missing backup: '+name)
    return {'status':'PASS','raw_originals':len(covered),'mutation_performed':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--manifest',required=True);parser.add_argument('--restore-base',action='store_true');args=parser.parse_args()
    try:print(json.dumps((restore_base if args.restore_base else verify)(args.repo.resolve(),args.manifest)))
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as error:print(json.dumps({'status':'FAIL','reason':str(error)}));raise SystemExit(2)
