"""Read-only actual-checkout readiness; never acquires locks or disposes artifacts."""
import argparse
import csv
import json
import os
import re
import subprocess
from pathlib import Path


def git(root, *args):
    result=subprocess.run(['git','-C',str(root),*args],capture_output=True,text=True)
    if result.returncode: raise ValueError('NATIVE_GIT_FAILED: '+ ' '.join(args))
    return result.stdout.strip()


def literal_directory(value):
    if not value or not Path(value).is_absolute(): raise ValueError('CHECKOUT_MISSING_OR_RELATIVE')
    path=Path(value)
    for part in [path,*path.parents]:
        if part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()):
            raise ValueError('CHECKOUT_REPARSE_POINT')
    if not path.is_dir(): raise ValueError('CHECKOUT_MISSING')
    return path.resolve()


def repo_identity(value):
    # Repository URLs are compared as identities, never evaluated as commands.
    match=re.fullmatch(r'(?:https://github.com/|git@github.com:)([^/]+/[^/]+?)(?:\.git)?/?',value)
    if match: return match[1].casefold()
    return os.path.normcase(os.path.abspath(value)) if Path(value).is_absolute() else value.casefold().removesuffix('.git')


def managed_temporary(root):
    manifest=root/'TEMPORARY/MANIFEST.csv'
    if not manifest.is_file(): return set()
    with manifest.open(encoding='utf-8-sig',newline='') as stream: rows=list(csv.DictReader(stream))
    required={'task_id','main_base_commit','path','created_at','topic','artifact_type','purpose','source_or_basis','status'}
    names=set()
    for row in rows:
        path=row.get('path','').replace('\\','/')
        if (not required.issubset(row) or row['status'] not in {'PROMOTED','SUPERSEDED','DISCARDABLE'}
            or not path.startswith('TEMPORARY/') or '..' in Path(path).parts or path in names):
            return set()
        names.add(path)
    return names|{'TEMPORARY/MANIFEST.csv'} if names else set()


def assess_identity(repo, checkout, target_repo):
    """Bind the caller's actual checkout and origin without requiring a clean task."""
    root=literal_directory(str(repo)); actual=literal_directory(checkout)
    if root!=actual: raise ValueError('EXECUTION_CHECKOUT_MISMATCH')
    if literal_directory(git(root,'rev-parse','--show-toplevel'))!=root: raise ValueError('CHECKOUT_NOT_REPO_ROOT')
    if not target_repo or repo_identity(git(root,'remote','get-url','origin'))!=repo_identity(target_repo):
        raise ValueError('TARGET_REPO_MISMATCH')
    return root


def assess(repo, checkout, target_repo, base=None, *, phase='pre-ready', evidence=None, task_id=None, allowed_staged_paths=()):
    root=assess_identity(repo,checkout,target_repo)
    head=git(root,'rev-parse','HEAD')
    if phase!='handoff':
        if not base or not re.fullmatch('[0-9a-f]{40}',base) or head!=base: raise ValueError('CHECKOUT_BASE_MISMATCH')
        remote=git(root,'ls-remote','origin','refs/heads/main').split()
        if not remote or remote[0]!=base: raise ValueError('REMOTE_MAIN_BASE_MISMATCH')
    allowed=managed_temporary(root)
    # -z preserves spaces, quoting and rename paths. Staged paths are task-owned
    # through the existing terminal scope/ownership gates; unstaged paths are not.
    raw=subprocess.run(['git','-C',str(root),'status','--porcelain=v1','-z','--untracked-files=all'],capture_output=True)
    if raw.returncode: raise ValueError('NATIVE_GIT_STATUS_FAILED')
    entries=iter(raw.stdout.decode('utf-8').split('\0')); blocked=[]
    for row in entries:
        if not row: continue
        status,path=row[:2],row[3:].replace('\\','/')
        affected=[path]
        if 'R' in status or 'C' in status:
            original=next(entries,None)
            if original is None: raise ValueError('GIT_RENAME_SOURCE_MISSING')
            affected.append(original.replace('\\','/'))
        for path in affected:
            if path.startswith('tools/.runtime/codex/') or path in allowed: continue
            if phase=='handoff' and status!='??' and status[1]==' ' and path in allowed_staged_paths: continue
            if phase=='handoff' and evidence and path==evidence and status in {'??',' M','AM',' M'}: continue
            classification='UNKNOWN_OR_UNRELATED'
            if path.startswith('HISTORY/backup/'):
                for parent in (root/path).parents:
                    if parent==root: break
                    manifest=parent/'manifest.json'
                    if manifest.is_file():
                        try:
                            if json.loads(manifest.read_text(encoding='utf-8-sig')).get('task_id')==task_id: classification='TASK_OWNED_ORPHAN_BACKUP'
                        except (ValueError,OSError): pass
                        break
            blocked.append({'path':path,'status':status,'classification':classification,'disposition':'PRESERVE_AND_STOP'})
    if blocked: return {'decision':'STOP','reason':'ACTUAL_CHECKOUT_NOT_READY','paths':blocked,'head':head}
    return {'decision':'PASS','phase':phase,'checkout':str(root),'head':head,'mutation_performed':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True); parser.add_argument('--checkout',required=True)
    parser.add_argument('--target-repo',required=True); parser.add_argument('--base')
    parser.add_argument('--identity-only',action='store_true')
    parser.add_argument('--phase',choices=['pre-ready','preflight','handoff'],default='pre-ready')
    parser.add_argument('--evidence'); parser.add_argument('--task-id')
    parser.add_argument('--stage-manifest')
    parser.add_argument('--input-blob')
    parser.add_argument('--allowed-staged-path',action='append',default=[])
    args=parser.parse_args()
    try:
        if args.identity_only:
            root=assess_identity(args.repo,args.checkout,args.target_repo)
            print(json.dumps({'decision':'PASS','checkout':str(root),'mutation_performed':False}))
            return 0
        allowed=set(args.allowed_staged_path)
        if args.evidence: allowed.add(args.evidence)
        if args.stage_manifest:
            manifest_path=Path(args.repo)/args.stage_manifest
            if not manifest_path.resolve().is_relative_to(Path(args.repo).resolve()): raise ValueError('STAGE_MANIFEST_OUTSIDE_REPO')
            manifest=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
            if manifest.get('task_id')!=args.task_id or not args.input_blob or manifest.get('authorized_input_blob')!=args.input_blob: raise ValueError('STAGE_MANIFEST_TASK_INPUT_NOT_BOUND')
            for path in manifest['task_changed_paths']:
                if Path(path).is_absolute() or '..' in Path(path).parts: raise ValueError('STAGE_PATH_OUTSIDE_REPO')
                allowed.add(path)
        result=assess(args.repo,args.checkout,args.target_repo,args.base,phase=args.phase,evidence=args.evidence,task_id=args.task_id,allowed_staged_paths=allowed)
    except (ValueError,OSError) as exc: result={'decision':'STOP','reason':str(exc),'mutation_performed':False}
    print(json.dumps(result)); return 0 if result['decision']=='PASS' else 2


if __name__=='__main__': raise SystemExit(main())
