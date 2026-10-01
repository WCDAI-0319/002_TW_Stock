"""Scoped deterministic integrity checks for the approved AI/Dot routing migration.

WORKSPACE_POLICY owns rules; this checker verifies that projection and the
migration's path boundary. It does not grant runtime or continuation permission.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
import subprocess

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
            'workflow_projection_sha256': projection['source_sha256'], 'changed_paths': paths}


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
