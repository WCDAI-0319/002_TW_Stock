"""Generate/check policy semantics and runtime-mapping projections; no independent table."""
from __future__ import annotations
import copy,hashlib,json,re
from pathlib import Path
try:
    from tools.runtime_levels import load_mapping,mapping_digest,MAPPING
except ModuleNotFoundError:
    from runtime_levels import load_mapping,mapping_digest,MAPPING


class ProjectionError(ValueError): pass


def canonical_contract(policy_text):
    blocks=re.findall(r'```workflow-routing-projection\s*\n(.*?)\n```',policy_text,re.DOTALL)
    if len(blocks)!=1:raise ProjectionError('WORKSPACE_POLICY must contain one routing projection block')
    payload=json.loads(blocks[0])
    return payload,hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def generated(root,routing):
    root=Path(root);result=copy.deepcopy(routing)
    contract,digest=canonical_contract((root/'CENTRAL/WORKSPACE_POLICY.md').read_text(encoding='utf8'))
    mapping=load_mapping(root);levels=mapping['levels'];manual=mapping['manual']
    automatic={level:row for level,row in levels.items() if row['automatic']}
    sealed=[level for level,row in levels.items() if row.get('sealed')]
    if (contract.get('runtime_mapping_owner')!=MAPPING or contract['automatic_levels']!=list(automatic)
            or contract.get('sealed_levels')!=sealed):
        raise ProjectionError('stable level authority drift')
    result['workflow_projection']={'source':'CENTRAL/WORKSPACE_POLICY.md','sha256':digest,'contract':contract,
        'runtime_mapping_source':MAPPING,'runtime_mapping_sha256':mapping_digest(mapping)}
    units=result['work_unit_routing'];units['profiles_low_to_high']=[r['profile'] for r in automatic.values()]
    units['nonautomatic_profiles']=list(manual)
    units['runtime_mapping']={r['profile']:[r['model'],r['reasoning']] for r in levels.values()}
    units['runtime_mapping'].update({p:[r['model'],r['reasoning']] for p,r in manual.items() if p!='PRO'})
    units['task_floors']={task:levels[level]['profile'] for task,level in contract['task_levels'].items()}
    units['task_levels']=contract['task_levels'];units['automatic_ceiling']=levels[contract['automatic_ceiling_level']]['profile']
    units['manual_authorization_scope']=contract['manual_authorization_scope']
    units['escalation']={'semantic_ambiguity_or_governance_risk':levels[contract['escalation_level']]['profile'],
        'three_or_more_interacting_modules_or_evidence_conflict_or_architecture_complexity':levels[contract['escalation_level']]['profile'],
        'manual_escalation':'RECOMMEND_ONLY_ABOVE_LEVEL_5__EXACT_TASK_UNIT_USER_COMMAND'}
    result['governance_skill_bundles']=contract['skill_bundles'];result['reserved_gates']=contract['reserved_gates']+list(manual)
    for key in ('task_classes','project_primary_skills','major_task_classes','path_skill_requirements','skill_responsibility','universal_ci_tests','action_owner_routing'):
        result[key]=copy.deepcopy(contract[key])
    result['continuation']=contract['continuation'];result['retry_accounting']=contract['retry_accounting']
    jev=result['jev_advisory'];jev['delegation_levels']=contract['jev_delegation']
    jev['automatic_runtime_ceiling']=units['automatic_ceiling']
    jev['gpt_runtime_default']={'level':'LEVEL_3',**levels['LEVEL_3']}
    return result


def generate(root):
    path=Path(root)/'CENTRAL/SKILL_ROUTING_POLICY.json'
    result=generated(root,json.loads(path.read_text(encoding='utf8')))
    path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    return verify(root)


def verify(root):
    root=Path(root);routing=json.loads((root/'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf8'))
    expected=generated(root,routing);projection=routing.get('workflow_projection',{});target=expected['workflow_projection']
    if projection.get('sha256')!=target['sha256']:raise ProjectionError('workflow-routing projection fingerprint drift')
    if projection!=target:raise ProjectionError('workflow-routing projection content/mapping drift')
    units=routing['work_unit_routing'];want=expected['work_unit_routing']
    labels={'profiles_low_to_high':'automatic runtime profiles drift','nonautomatic_profiles':'nonautomatic runtime profiles drift'}
    for key in ('profiles_low_to_high','nonautomatic_profiles','runtime_mapping','task_floors','task_levels','automatic_ceiling','manual_authorization_scope','escalation'):
        if units.get(key)!=want.get(key):raise ProjectionError(labels.get(key,key+' projection drift'))
    for key,label in [('governance_skill_bundles','governance skill bundles drift'),('reserved_gates','reserved decision gates drift'),('continuation','same-Job continuation projection drift'),('retry_accounting','retry accounting projection drift')]:
        if routing.get(key)!=expected.get(key):raise ProjectionError(label)
    for key in ('task_classes','project_primary_skills','major_task_classes','path_skill_requirements','skill_responsibility','universal_ci_tests','action_owner_routing'):
        if routing.get(key)!=expected.get(key):raise ProjectionError('skill '+key+' projection drift')
    for key in ('delegation_levels','automatic_runtime_ceiling','gpt_runtime_default'):
        if routing['jev_advisory'].get(key)!=expected['jev_advisory'].get(key):raise ProjectionError('Jev '+key+' drift')
    return {'status':'PASS','source_sha256':target['sha256'],'runtime_mapping_sha256':target['runtime_mapping_sha256']}


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--generate',action='store_true');args=parser.parse_args()
    try:print(json.dumps(generate(args.repo) if args.generate else verify(args.repo)))
    except (OSError,ValueError,KeyError) as exc:print(json.dumps({'status':'FAIL','reason':str(exc)}));raise SystemExit(2)
