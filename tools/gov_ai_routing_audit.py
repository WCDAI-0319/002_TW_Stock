"""Scoped deterministic integrity checks for the approved AI/Dot routing migration.

WORKSPACE_POLICY owns rules; this checker verifies that projection and the
migration's path boundary. It does not grant runtime or continuation permission.
"""
from __future__ import annotations

import json
import copy
import re
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

TASK = 'GOV-AI-ROUTING-61SOL-DOT-SUPERVISOR-20261001'
BASE = '7f3f9d9d170c41fbf7e23b7631f55c3251690d19'
DATA_ROOT = 'DATA/derived/gov_ai_routing_dot61_20261001/'
BACKUP_ROOT = 'HISTORY/backup/2026-10-01-gov-ai-routing-dot61/'
REPORT = 'RESULTS/' + TASK + '.md'
APPROVED_PLAN = 'HISTORY/decisions/2026-10-01-ai-routing-dot61-approved-plan.md'
MUTABLE_PATHS = {
    'README.md', '.codex/config.toml', 'CENTRAL/WORKSPACE_POLICY.md', 'CENTRAL/SKILL_ROUTING_POLICY.json',
    'CENTRAL/ACTIVE_JOB_CONTRACT.json', 'CENTRAL/CURRENT_STATUS.md',
    'CENTRAL/MAINLINE_AUTHORIZATION.json', 'CENTRAL/ARCHITECTURE_REVIEW_STATE.json',
    'tools/work_unit_router.py', 'tools/job_controller.py',
    'tools/workflow_policy_projection.py', 'tools/governance_contract_audit.py',
    'tools/gov_ai_routing_audit.py', 'tests/test_work_unit_router.py',
    'tests/test_govauto2_continuation.py', 'tests/test_workflow_policy_projection.py',
    'tests/test_jev_checkpoints.py',
    'tests/test_gov_ai_routing_dot.py', '.github/workflows/governance.yml',
    'HISTORY/backup/BACKUP_HISTORY.md', REPORT, APPROVED_PLAN,
}


def scope_conflicts(paths):
    return sorted(p for p in paths if p not in MUTABLE_PATHS
                  and not p.startswith(DATA_ROOT) and not p.startswith(BACKUP_ROOT))


def verify_scope(root: Path, base: str = BASE):
    """Git path metadata only; no outcome, historical artifact or raw-data reads."""
    changed = subprocess.check_output(
        ['git', 'diff', '--name-only', base, '--'], cwd=root, text=True, stderr=subprocess.PIPE).splitlines()
    untracked = subprocess.check_output(
        ['git', 'ls-files', '--others', '--exclude-standard'], cwd=root, text=True).splitlines()
    conflicts = scope_conflicts(changed + untracked)
    if conflicts:
        raise ValueError('out-of-scope migration paths: ' + ','.join(conflicts))
    return sorted(set(changed + untracked))


def audit(root: Path):
    try:
        from tools.workflow_policy_projection import verify
        from tools.job_authority import load_effective_authority
    except ModuleNotFoundError:
        from workflow_policy_projection import verify
        from job_authority import load_effective_authority
    projection = verify(root)
    conflicts = responsibility_conflicts(root)
    if conflicts: raise ValueError('; '.join(conflicts))
    conformance = orchestration_conformance(root)
    authority = load_effective_authority(root)
    policy = json.loads((root / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf-8'))
    import tomllib
    runtime_default = tomllib.loads((root / '.codex/config.toml').read_text(encoding='utf-8'))
    # Operator launch preferences are evidence, not another routing authority.
    # A mapping migration must not require rewriting task semantics/config.
    if not runtime_default.get('model') or not runtime_default.get('model_reasoning_effort'):
        raise ValueError('repo launch preferences missing; no runtime activation inferred')
    continuation = policy['continuation']
    if (continuation.get('supervisor_role') != 'SUPERVISOR'
            or continuation.get('current_actor') != 'DOT'
            or continuation.get('canonical_executor') != 'CODEX_SINGLE_WRITER'
            or continuation.get('permission_layer') != 'VENDOR_INDEPENDENT_DETERMINISTIC'):
        raise ValueError('supervisor ownership/projection drift')
    if (policy['jev_advisory'].get('automatic_runtime_ceiling') != policy['work_unit_routing']['automatic_ceiling']
            or policy['jev_advisory'].get('manual_runtime_effect') != 'RECOMMENDATION_ONLY'):
        raise ValueError('Jev runtime advisory drift')
    for relative in ('README.md', 'AGENTS.md', 'CENTRAL/WORKSPACE_POLICY.md',
                     'CENTRAL/SKILL_ROUTING_POLICY.json', 'CENTRAL/ACTIVE_JOB_CONTRACT.json',
                     'CENTRAL/SPEC.md', 'CENTRAL/ROADMAP.md', 'tools/job_controller.py'):
        if 'openclaw' in (root / relative).read_text(encoding='utf-8').lower():
            raise ValueError('retired active supervisor name: ' + relative)
    paths = []
    if authority['pointer'].get('task_id') == TASK:
        paths = verify_scope(root)
        if authority['job'] != 'JOB4_5' or authority['pointer']['job_status'] != 'ACTIVE':
            raise ValueError('migration changed Job state')
        if (authority['pointer']['uses_2026_outcomes'] is not False
                or authority['authorization'].get('uses_2026_outcomes') is not False):
            raise ValueError('migration opened sealed outcomes')
    return {'status': 'PASS', 'total_unresolved': 0,
            'workflow_projection_sha256': projection['source_sha256'], 'changed_paths': paths,
            'orchestration_conformance': conformance}


def orchestration_conformance(root: Path):
    """Executable existing-owner probes, not another policy or native activation claim."""
    from tools import execution_planner as ep, work_unit_router as router, skill_router
    from tools.jev_adapter import JevUnavailable
    task='GOVERNANCE-CONFORMANCE-FIXTURE'
    md=dict(task_id=task,task_class='governance_repair',dispatch_base_commit='a'*40,
            input_blob='b'*40,mainline_job='JOB4',authority_mode='ACTIVE_JOB',
            executor_thread_id='fixture-root',target_repo='WCDAI-0319/002_TW_Stock',
            execution_checkout=str(root),intent_schema=ep.INTENT_SCHEMA,
            execution_scope='ROADMAP_JOB',uses_2026_outcomes='false')
    source=dict(goal='Check Planner consumes existing delegation rules',priorities=['reuse'],
                hard_boundaries=['no scientific execution'],acceptance=['conformance PASS'],
                reserved_decisions=['FREEZE'],dynamic_branches={},
                authority_envelope=dict(paths=['tools/**','RESULTS/**'],actions=['GOVERNANCE_SEMANTICS']))
    def row(n,deps=()):
        return dict(unit_id=n,goal='Read bounded metadata '+n,task_type='repository_cleanup',
                    runtime_kind='MECHANICAL_METADATA',reads=[],validates=[],mutates=[],
                    reserved=[],actions=[],inputs={d:dict(unit=d,projection=['result']) for d in deps},
                    outputs=['result'],side_effects=[])
    def facts(handle,domain):
        return dict(mode='CHILD',lineage=task,domain=domain,
                    handles=[dict(handle=handle,lineage=task,domain=domain,available=True,
                                  trustworthy=True,profile='LUNA_MEDIUM')],
                    new_agent_reason='prior_unavailable',baton_pointer='RESULTS/exact-fixture-baton.json',shared_state=[])
    def unavailable(_): raise JevUnavailable('CONFORMANCE_HAS_NO_EXTERNAL_ADVISER')
    rows=[row('A'),row('B'),row('C',['A'])]
    inventory=dict(reads=[],validations=[],mutations=[],artifacts=[],
                   routing_facts={'A':facts('child-a','metadata'),'B':facts('child-b','review'),
                                  'C':facts('child-a','metadata')})
    p=ep.compile_plan(root,md,source,inventory,units=rows,adviser=unavailable)
    if (not p['units_by_id']['A']['runtime']['reused_agent_or_thread']
            or p['units_by_id']['A']['runtime']['reuse_handle_or_baton_pointer']!='child-a'):
        raise ValueError('Planner reuse conformance: available child bypassed')
    if p['execution_waves']!=[['A','B'],['C']]: raise ValueError('Planner parallel/dependency conformance')
    def rejects(call,label):
        try:call()
        except ValueError:return
        raise ValueError('conformance guard did not reject '+label)
    rejects(lambda:ep.verify_routed_activation(p['units_by_id']['A']['runtime'],
              {'thread_id':'wrong-child'},'fixture-root'),'wrong selected activation')
    ledger=ep.ExecutionLedger(p);ledger.record_unit('A',{'result':1},runtime_profile='LUNA_MEDIUM')
    before=dict(p['binding']);p['ledger']['retry_binding']={'store':'original-lock-store'}
    ledger.replan('A','OUTPUT_EQUIVALENT',reason='identical fixture output',outputs={'result':1})
    if p['binding']!=before or p['ledger']['retry_binding']!={'store':'original-lock-store'}:
        raise ValueError('same-lock continuity conformance')
    completed=copy.deepcopy((p['routing_facts']['A'],p['units_by_id']['A'],p['ledger']['units']['A']))
    snapshot=copy.deepcopy(p)
    ledger.refresh_routing({'C':facts('child-c','metadata')},reason='Fresh pending fixture inventory')
    if completed!=(p['routing_facts']['A'],p['units_by_id']['A'],p['ledger']['units']['A']):
        raise ValueError('completed routing snapshot changed')
    ep.validate_plan_transition(snapshot,p);ep.verify_derived_plan(root,p)
    snapshot=copy.deepcopy(p);changed=copy.deepcopy(p);changed_ledger=ep.ExecutionLedger(changed)
    changed['routing_facts']['A']['new_agent_reason']='prior_missing'
    changed_ledger._amend('Neutral DONE routing fact rewrite','ROUTING_FACTS',added=['A'])
    rejects(lambda:ep.validate_plan_transition(snapshot,changed),'runtime-neutral completed routing fact')
    pending_inventory=dict(reads=[],validations=[],mutations=[],artifacts=[],
        routing_facts={n:{**facts('unused','metadata'),'handles':[]} for n in ('P','Q')})
    pending=ep.compile_plan(root,md,source,pending_inventory,units=[row('P'),row('Q')],adviser=None)
    snapshot=copy.deepcopy(pending);pending_ledger=ep.ExecutionLedger(pending)
    pending_ledger.refresh_routing({'P':facts('child-p','metadata')},reason='Pending shared fixture inventory')
    if pending['amendments'][-1]['added']!=['P','Q']:raise ValueError('pending peer routing subjects omitted')
    ep.validate_plan_transition(snapshot,pending);ep.verify_derived_plan(root,pending)
    pending['dynamic_branches']['META']=dict(task_type='repository_cleanup',paths=['tools/**'],actions=[])
    ep._seal(pending);snapshot=copy.deepcopy(pending)
    pending_ledger.instantiate('META',row('D'),reason='Authorized same-domain fixture append',
        routing_facts={**facts('unused','metadata'),'handles':[]})
    if pending['units_by_id']['D']['runtime']['reuse_handle_or_baton_pointer']!='child-p':
        raise ValueError('dynamic child bypassed pending reuse inventory')
    ep.validate_plan_transition(snapshot,pending);ep.verify_derived_plan(root,pending)
    replacement=ep._route_unit(root,p['binding'],row('N'),cache={},routing_facts={
        **facts('unused','replacement'),'handles':[],'activated_thread_id':'host-returned-child'})
    ep.verify_routed_activation(replacement,{'thread_id':'host-returned-child'},'fixture-root')
    rejects(lambda:ep.verify_routed_activation(replacement,{'thread_id':'unrelated-child',
        'activation_baton_pointer':replacement['reuse_handle_or_baton_pointer']},'fixture-root'),'circular activation baton')
    unbound={k:v for k,v in replacement.items() if k!='activated_thread_id'}
    rejects(lambda:ep.verify_routed_activation(unbound,{'thread_id':'host-returned-child'},'fixture-root'),'unbound activation')
    another=ep._route_unit(root,p['binding'],row('N2'),cache={},routing_facts={
        **facts('unused','independent-replacement'),'handles':[],
        'baton_pointer':'RESULTS/another-baton.json','activated_thread_id':'host-returned-child'})
    if router.routing_manifest(task,[replacement,another])['execution_waves']!=[['N'],['N2']]:
        raise ValueError('same activated replacement actor scheduled in parallel')
    fallback=ep.optimize_choices({'A':['A','B'],'B':['B','A']},{},adviser=unavailable)
    if fallback.get('skip_reason')!='jev_unavailable':raise ValueError('optional adviser fallback conformance')
    policy=skill_router.load_policy(root/'CENTRAL/SKILL_ROUTING_POLICY.json')
    check_md=dict(task_id=task,task_class='governance_repair',dispatch_base_commit='a'*40,
                  scope_paths='tools/execution_planner.py',task_actions='GOVERNANCE_SEMANTICS',
                  use_skills='SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md',
                  required_skills='SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md')
    terminal=skill_router.selected_check_commands(root,check_md,policy)
    focused=skill_router.selected_check_commands(root,check_md,policy,validation_layer='UNIT')
    if (len(focused)>=len(terminal) or 'governance_full_regressions' not in {c['id'] for c in terminal}):
        raise ValueError('validation layer conformance')
    calls=[]
    run=lambda:calls.append(1) or {'exit_code':0}
    ledger.check_once('fixture-check','same-fingerprint',run)
    ledger.check_once('fixture-check','same-fingerprint',run)
    if calls!=[1]:raise ValueError('check deduplication conformance')
    contract=ep.child_contract(p,'A',p['units_by_id']['A']['skills'][0])
    rejects(lambda:ep.validate_child_result(contract,{'status':'DONE','sibling':'forbidden'}),'child cascade')
    writer=row('W');writer.pop('runtime_kind');writer.update(mutates=['tools/fixture.py'],
                  side_effects=['tools/fixture.py'],actions=['GOVERNANCE_SEMANTICS'])
    rejects(lambda:ep._route_unit(root,p['binding'],writer,cache={},routing_facts=facts('child-a','metadata')),'child canonical writer')
    names=('JOB53 reuse/parallel','G10 actual child activation','G3 same-lock deterministic repair',
           'G9 optional adviser fallback','Unit/Milestone/Terminal boundaries','stage/check duplication',
           'checkpoint trigger versus invocation scope','canonical writer versus delegated workers')
    return dict(status='PASS',fixture_only=True,native_activation_claim=False,
                seams=[dict(seam=n,probe='PASS',classification='BACKLOG_ONLY' if n==names[6] else 'PASS') for n in names],
                naming_backlog='NEXT_RUNTIME_RECOMMENDATION shared name; existing owner retained')


def responsibility_conflicts(root: Path):
    """Rule Audit subcheck over the exact active policy/Skill/lifecycle seam."""
    try:
        from tools.workflow_policy_projection import canonical_contract
        from tools.skill_router import load_skill_procedure
    except ModuleNotFoundError:
        from workflow_policy_projection import canonical_contract
        from skill_router import load_skill_procedure
    conflicts = []
    contract, _ = canonical_contract((root/'CENTRAL/WORKSPACE_POLICY.md').read_text(encoding='utf-8'))
    if contract.get('skill_responsibility', {}).get('when_owner') != 'CENTRAL/WORKSPACE_POLICY.md':
        conflicts.append('WHEN owner must be WORKSPACE_POLICY')
    paths = sorted({p for chain in contract['project_primary_skills'].values() for p in chain})
    how = {}; commands = {}; domain_commands = set(); domain_suites = set()
    for relative in paths:
        try:
            procedure = load_skill_procedure(root, relative)
            if any(k in procedure for k in ('when_owner','required_task_classes','skill_triggers')):
                conflicts.append('duplicate WHEN owner: '+relative)
            text = (root/relative).read_text(encoding='utf-8')
            if re.search(r'(every|all) (?:new |unrelated )?terminal[^\n]*(?:model|validation|lifecycle)', text, re.I):
                conflicts.append('conditional policy versus unconditional Skill trigger: '+relative)
            for check in procedure['checks'] + procedure['major_checks']:
                identity = check['id']
                if identity in how: conflicts.append('duplicate HOW owner: '+identity+' '+how[identity]+' '+relative)
                how[identity] = relative
                argv = check['argv']
                command=tuple(argv)
                if command in commands and commands[command]!=relative:
                    conflicts.append('duplicate HOW command owner: '+commands[command]+' '+relative)
                commands[command]=relative
                if len(argv)>1 and argv[0]=='python' and argv[1].startswith('tools/'):
                    if argv[1] not in ('tools/workflow_policy_projection.py',): domain_commands.add(argv[1].split('/')[-1])
                if argv[:3]==['python','-m','unittest']:domain_suites.update(argv[3:])
        except (OSError, ValueError, KeyError, TypeError) as error:
            conflicts.append('invalid/duplicate HOW procedure: '+relative+' '+str(error))
    for relative in ('tools/validate_terminal_evidence.ps1','tools/finalize_dispatch.ps1','tools/ack_dispatch.ps1','.github/workflows/governance.yml'):
        path=root/relative
        if not path.is_file():continue
        text=path.read_text(encoding='utf-8')
        for command in sorted(domain_commands):
            if command in text:conflicts.append('generic lifecycle domain bypass: '+relative+' '+command)
        for suite in sorted(domain_suites):
            if re.search(r'(?<![A-Za-z0-9_])'+re.escape(suite)+r'(?![A-Za-z0-9_])',text):
                conflicts.append('generic CI domain-suite bypass: '+relative+' '+suite)
    return conflicts


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.repo)))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(json.dumps({'status': 'FAIL', 'reason': str(error)}))
        raise SystemExit(2)
