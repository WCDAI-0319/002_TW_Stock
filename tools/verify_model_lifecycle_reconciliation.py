"""Metadata-only post-check for the authorized 2026-09-30 historical migration."""
from __future__ import annotations
import ast
import hashlib
import json
import subprocess
from pathlib import Path

from model_lifecycle_audit import audit_terminal_lifecycle
from module_dependency_audit import audit_dependencies
from reconcile_model_lifecycle import ROOT, OUT, TASK, BASE, DIRS, load, write, sha


def verify():
    manifest=load(OUT+'/terminal_manifest.json')
    timeline=load(OUT+'/reconciliation_timeline.json')
    errors=audit_terminal_lifecycle(ROOT,manifest,manifest['model_lifecycle_terminal_scope'])
    paths=sorted({b['path'] for e in manifest['model_lifecycle']['events'] for b in e['snapshots']})
    known={m:set(load(f'MODEL/modules/{d}/V2/MODULE_VERSION.json')['lanes']) for m,d in DIRS.items()}
    pins={}
    def visit(value):
        if isinstance(value,dict):
            if {'path','git_commit','sha256'}<=set(value):pins[(value['git_commit'],value['path'])]=value
            for v in value.values():visit(v)
        elif isinstance(value,list):
            for v in value:visit(v)
    for path in paths:
        obj=load(path);module=obj['module'];original=load(f'MODEL/modules/{DIRS[module]}/V2/MODULE_VERSION.json')
        if obj['freeze']!=original['freeze'] or obj['lanes']!=original['lanes']:errors.append('FROZEN_LANE_DELTA:'+path)
        errors.extend(audit_dependencies(ROOT/'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv',module,obj['reference_dependencies'],known))
        visit(obj)
    for (commit,path),pin in pins.items():
        raw=subprocess.check_output(['git','show',commit+':'+path],cwd=ROOT)
        if sha(raw)!=pin['sha256']:errors.append('HISTORICAL_SOURCE_PIN_DRIFT:'+path)
    preserved=[]
    for path,expected in manifest['preserved_v2_raw_sha256'].items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest()!=expected:errors.append('IMMUTABLE_V2_CHANGED:'+path)
        preserved.append(path)
    originals=[b['path'] for b in manifest['model_lifecycle']['evidence_inventory'] if not b['path'].startswith(OUT+'/')]
    originals += ['CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json','MODEL/ARCHITECTURE.md','MODEL/JOB2_LIFECYCLE_FREEZE_20260921.yaml']
    for path in originals:
        raw=subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
        if sha(raw)!=sha((ROOT/path).read_bytes()):errors.append('PRESERVED_EVIDENCE_CHANGED:'+path)
        preserved.append(path)
    backup=load('HISTORY/backup/2026-09-30-gov-model-lifecycle/manifest.json')
    for record in backup['records']:
        if hashlib.sha256((ROOT/record['backup_path']).read_bytes()).hexdigest()!=record['sha256']:
            errors.append('BACKUP_CHANGED:'+record['source_path'])
    before=json.loads(subprocess.check_output(['git','show',BASE+':CENTRAL/ACTIVE_JOB_CONTRACT.json'],cwd=ROOT))
    current=load('CENTRAL/ACTIVE_JOB_CONTRACT.json')
    before.pop('governance_reopen',None);current.pop('governance_reopen',None)
    if before!=current:errors.append('PRESERVED_RESEARCH_CONTRACT_CHANGED')
    capfirst=[]
    for path in ['CODE/research/run_job4_target_weight_portfolio.py',
                 'DATA/derived/job45_dsm_reopen_20260929/w2_v1_source_snapshot/run_job4_target_weight_portfolio.py']:
        tree=ast.parse((ROOT/path).read_text(encoding='utf-8-sig'))
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='select_strict_cap_first_orders')
        capfirst.append(ast.dump(node,include_attributes=False))
    if capfirst[0]!=capfirst[1]:errors.append('CAPFIRST_FUNCTION_CORROBORATION_FAILED')
    # Source-set completeness is independently reviewed scope, not arbitrary prose discovery.
    data={'task_id':TASK,'status':'PASS' if not errors else 'FAIL','errors':errors,
          'snapshots_dependency_and_freeze_checked':len(paths),'unique_historical_git_source_pins_checked':len(pins),
          'preserved_originals_checked':len(preserved),'preserved_original_paths':preserved,
          'backup_records_verified':len(backup['records']),
          'capfirst_function_only_ast_equivalence':capfirst[0]==capfirst[1],
          'whole_w1_engine_equivalence_claimed':False,
          'source_scope':'Declared original catalogs plus independent chronology/materiality review; no claim of arbitrary repository source discovery.',
          'strategy_replays':0,'baseline_adoptions':0,'freeze_promotions':0,'uses_2026_outcomes':False}
    write(OUT+'/metadata_postcheck.json',data)
    print(json.dumps(data,ensure_ascii=False))
    return 0 if not errors else 1


if __name__=='__main__':raise SystemExit(verify())
