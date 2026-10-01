"""Read-only row assessment. VALIDATED never grants MOVE or deletion permission."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def literal(path):
    value=Path(path)
    if not value.is_absolute() or '..' in value.parts: raise ValueError('NON_LITERAL_PATH')
    for part in [value,*value.parents]:
        if part.is_symlink() or (hasattr(part,'is_junction') and part.is_junction()): raise ValueError('REPARSE_PATH')
    return value.resolve()


def inventory(root):
    if not root.is_dir(): raise ValueError('INVENTORY_ROOT_MISSING')
    rows=[]
    for path in sorted(root.rglob('*')):
        literal(path)
        if path.is_file(): rows.append({'path':path.relative_to(root).as_posix(),'bytes':path.stat().st_size,'sha256':digest(path)})
    return rows


def current_reference_inventory(root):
    """Current authority/code pointers only; no results or historical research scan."""
    paths=set()
    for directory in ['CENTRAL','MODEL','CODE','tools','SKILLS','docs','.github','.codex']:
        base=root/directory
        if base.is_dir():
            for path in base.rglob('*'):
                if path.is_file() and path.suffix in {'.md','.json','.py','.ps1','.yml','.yaml','.toml','.csv'} and not any(part in {'.runtime','__pycache__'} for part in path.parts): paths.add(path)
    for name in ['README.md','AGENTS.md','DATA/DATA_CATALOG.md','DATA/SOURCE_MANIFEST.md','DATA/FOUNDATION_REFERENCE_MANIFEST.csv']:
        path=root/name
        if path.is_file(): paths.add(path)
    return [{'path':path.relative_to(root).as_posix(),'sha256':digest(path)} for path in sorted(paths)]


def validate_rows(repo, rows, authorization_path, authorization_sha256, task_id, *, phase='assessment'):
    """Caller retains user authority; hash-bound allowlist is an additional guard.

    All rows are assessed independently. No writes, relocation, subprocess or
    permission grant occurs, including when every validation condition passes.
    """
    results=[]
    try:
        auth_path=literal(authorization_path)
        if digest(auth_path)!=authorization_sha256: raise ValueError('AUTHORIZATION_HASH_MISMATCH')
        auth=json.loads(auth_path.read_text(encoding='utf-8-sig'))
        if not task_id or auth.get('task_id')!=task_id or auth.get('approval')!='EXPLICIT_USER_APPROVAL': raise ValueError('CURRENT_TASK_AUTHORIZATION_MISSING')
        root=literal(repo)
        if phase not in {'assessment','verify'}: raise ValueError('UNKNOWN_PHASE')
        allowed={r['row_id']:r for r in auth['rows']}
        if len(allowed)!=len(auth['rows']): raise ValueError('AMBIGUOUS_AUTHORIZATION_ROW')
        auth_error=None
    except (ValueError,KeyError,OSError,TypeError) as exc: auth_error=str(exc)
    seen=set()
    for row in rows:
        try:
            if auth_error: raise ValueError(auth_error)
            row_id=row['row_id']
            if row_id in seen: raise ValueError('DUPLICATE_ROW')
            seen.add(row_id)
            if row.get('task_id')!=task_id or allowed.get(row_id)!=row: raise ValueError('ROW_NOT_EXACTLY_ALLOWLISTED')
            if row.get('provenance')!='KNOWN' or row.get('unique_evidence')!='PRESERVED': raise ValueError('PROVENANCE_OR_UNIQUENESS_UNKNOWN')
            if row.get('source_class')!='ABORTED_OR_PRELOCK': raise ValueError('CANONICAL_BACKUP_OWNERSHIP_RESERVED')
            source=literal(row['source']); source_root=literal(row['source_root'])
            external=literal(row['external_root']); destination=literal(row['destination']); rollback=literal(row['rollback'])
            if not source_root.is_relative_to(root) or not source.is_relative_to(source_root) or source==source_root: raise ValueError('SOURCE_OUT_OF_BOUNDS')
            if external.is_relative_to(root) or not external.is_dir(): raise ValueError('EXTERNAL_ROOT_INVALID')
            for path in [destination,rollback]:
                if not path.is_relative_to(external) or path==external: raise ValueError('DESTINATION_OUT_OF_BOUNDS')
                if path.is_relative_to(root): raise ValueError('DESTINATION_INSIDE_CHECKOUT')
            if destination.is_relative_to(rollback) or rollback.is_relative_to(destination): raise ValueError('ROLLBACK_NOT_INDEPENDENT')
            owner=Path(row['canonical_owner'])
            refs=row['reference_owners']
            coverage=current_reference_inventory(root)
            if row.get('reference_inventory')!=coverage or sorted(refs)!=sorted(item['path'] for item in coverage): raise ValueError('REFERENCE_COVERAGE_INCOMPLETE_OR_STALE')
            if owner.is_absolute() or '..' in owner.parts or not refs or owner.as_posix() not in refs: raise ValueError('CANONICAL_OWNER_OR_REFERENCE_COVERAGE_MISSING')
            for ref in refs:
                path=Path(ref)
                if path.is_absolute() or '..' in path.parts: raise ValueError('REFERENCE_OWNER_OUT_OF_BOUNDS')
                authority=literal(root/path)
                if not authority.is_relative_to(root) or not authority.is_file(): raise ValueError('REFERENCE_OWNER_MISSING')
                text=unquote(authority.read_text(encoding='utf-8-sig')).replace('\\','/').casefold()
                if source.as_posix().casefold() in text or source.relative_to(root).as_posix().casefold() in text: raise ValueError('UNIQUE_LIVE_REFERENCE')
            expected=row['inventory']
            names=set()
            for item in expected:
                path=Path(item['path'])
                if path.is_absolute() or '..' in path.parts or path.as_posix() in names or not item['path']:
                    raise ValueError('INVENTORY_PATH_INVALID')
                if not isinstance(item['bytes'],int) or isinstance(item['bytes'],bool) or item['bytes']<0: raise ValueError('INVENTORY_SIZE_INVALID')
                names.add(path.as_posix())
            expected=sorted(expected,key=lambda item:item['path'])
            if not expected: raise ValueError('EMPTY_SOURCE_INVENTORY')
            if source.exists():
                if inventory(source)!=expected: raise ValueError('SOURCE_INVENTORY_MISMATCH')
            elif phase!='verify': raise ValueError('SOURCE_MISSING')
            else:
                # An absent source needs a separately preserved pre-move
                # observation; an allowlisted inventory alone is not proof.
                proof=row.get('source_inventory_reference',{})
                proof_path=literal(proof.get('path',''))
                if not proof_path.is_relative_to(external): raise ValueError('SOURCE_PROOF_OUT_OF_BOUNDS')
                if digest(proof_path)!=proof.get('sha256'): raise ValueError('SOURCE_PROOF_HASH_MISMATCH')
                observed=json.loads(proof_path.read_text(encoding='utf-8-sig'))
                if (observed.get('task_id')!=task_id or literal(observed.get('source',''))!=source
                    or observed.get('inventory')!=expected or observed.get('observation')!='PRE_MOVE_SOURCE_INVENTORY'):
                    raise ValueError('SOURCE_PROOF_IDENTITY_MISMATCH')
            # Verification covers every byte and all extras, not only sampled members.
            for name,path in [('DESTINATION',destination),('ROLLBACK',rollback)]:
                if phase=='verify' or path.exists():
                    if inventory(path)!=expected: raise ValueError(name+'_INVENTORY_MISMATCH')
            if phase=='verify':
                for item in expected:
                    if (destination/item['path']).read_bytes()!=(rollback/item['path']).read_bytes(): raise ValueError('RESTORE_BYTES_UNREACHABLE')
            results.append({'row_id':row_id,'decision':'VALIDATED','phase':phase,'inventory_files':len(expected),
                            'movement_authorized':False,'mutation_performed':False,'restore_reachable':phase=='verify'})
        except (ValueError,KeyError,OSError,TypeError) as exc:
            results.append({'row_id':row.get('row_id'),'decision':'STOP_ROW','reason':str(exc),'movement_authorized':False,'mutation_performed':False})
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['repo','rows','authorization','authorization-sha256','task-id']: parser.add_argument('--'+name,required=True)
    parser.add_argument('--phase',choices=['assessment','verify'],default='assessment')
    args=parser.parse_args()
    result=validate_rows(args.repo,json.loads(Path(args.rows).read_text(encoding='utf-8-sig')),args.authorization,args.authorization_sha256,args.task_id,phase=args.phase)
    print(json.dumps(result)); return 0 if result and all(row['decision']=='VALIDATED' for row in result) else 2


if __name__=='__main__': raise SystemExit(main())
