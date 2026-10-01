"""Read-only live audit: operational negative reproductions in disposable Git fixtures.

The local finalizer coverage fixture stubs remote CI/ACK and terminal-validator,
as its existing unittest fixture does. No stub is used on the live transaction.
"""
import json
import re
import hashlib
import shutil
import subprocess
from pathlib import Path

from tests.test_preflight_governance_reopen import GovernanceReopenTests
from tests.test_terminal_workflow_reliability import FinalizerArchitectureReviewStateTests

ROOT = Path.cwd()
RESULTS = []


def normal(repo):
    result = subprocess.run(
        ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
         str(ROOT / 'tools/do_job_preflight.ps1'), '-RepoPath', str(repo)],
        cwd=repo, capture_output=True, text=True)
    rows = [line for line in result.stdout.splitlines() if line.startswith('{')]
    return result.returncode, json.loads(rows[-1]) if rows else {'error': result.stdout + result.stderr}


fixture = GovernanceReopenTests()
temporary, repo, base = fixture._repo()
with temporary:
    actual = repo.parent / (repo.name + '-actual-checkout')
    fixture._git(repo, 'clone', '--branch', 'main', fixture._git(repo, 'remote', 'get-url', 'origin'), str(actual))
    (actual / 'unique-evidence.txt').write_text('fixture preserved evidence')
    actual_dirty = fixture._git(actual, 'status', '--porcelain')
    fixture._git(repo, 'checkout', 'gpt-dispatch')
    input_path = repo / 'CENTRAL/CODEX_INPUT.md'
    state_path = repo / 'CENTRAL/CODEX_JOB_STATE.md'
    input_path.write_text(input_path.read_text() + f'execution_checkout: {actual.as_posix()}\n')
    input_blob = fixture._git(repo, 'hash-object', str(input_path))
    state = re.sub(r'input_hash_or_blob: [a-f0-9]+', 'input_hash_or_blob: ' + input_blob, state_path.read_text())
    state_path.write_text(state + f'execution_checkout: {actual.as_posix()}\n')
    fixture._commit(repo, 'bind actual checkout outside staging')
    fixture._git(repo, 'push', 'origin', 'gpt-dispatch')
    fixture._git(repo, 'checkout', 'main')
    staging_clean = not fixture._git(repo, 'status', '--porcelain')
    code, payload = normal(repo)
    RESULTS.append({'case': 1, 'normal_no_testmode': True, 'staging_clean_before': staging_clean,
                    'bound_actual_is_git_checkout': (actual / '.git').exists(), 'bound_actual_status': actual_dirty,
                    'dirty_bound_actual_preserved': (actual / 'unique-evidence.txt').exists(),
                    'exit': code, 'observed': payload,
                    'finding': 'execution_checkout is not enforced; staging is inspected instead of bound actual target'})

temporary, repo, base = fixture._repo()
with temporary:
    source = repo / 'HISTORY/backup/approved-fixture'
    source.mkdir(parents=True)
    inventory = []
    for index in range(25):
        path = source / f'file-{index}.txt'
        raw = f'Unique disposable evidence {index}\n'.encode()
        path.write_bytes(raw)
        inventory.append({'path': path.name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    before_code, before = normal(repo)
    relocated = repo.parent / (repo.name + '-relocated')
    rollback = repo.parent / (repo.name + '-rollback')
    shutil.copytree(source, rollback)
    source.rename(relocated)
    verified = all(len((location / row['path']).read_bytes()) == row['bytes']
                   and hashlib.sha256((location / row['path']).read_bytes()).hexdigest() == row['sha256']
                   for location in [relocated, rollback] for row in inventory)
    expected_input = fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md')
    code, payload = normal(repo)
    acquired = fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch')
    code2, payload2 = normal(repo)
    RESULTS.append({'case': 5, 'normal_no_testmode': True, 'pre_relocation_exit': before_code,
                    'pre_relocation': before, 'relocated_files': 25, 'both_copies_hash_verified': verified,
                    'first_exit': code, 'first_decision': payload.get('decision'),
                    'base_matches': payload.get('main_head') == base,
                    'input_matches': payload.get('input_blob') == expected_input,
                    'second_exit': code2, 'second': payload2,
                    'one_lock_unchanged': acquired == fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch')})

for variant in ['orphan', 'temporary', 'stale_main', 'active_task']:
    temporary, repo, base = fixture._repo(**({'active_task_id': 'OTHER'} if variant == 'active_task' else {}))
    with temporary:
        if variant == 'orphan':
            path = repo / 'HISTORY/backup/orphan/unique.md'
            path.parent.mkdir(parents=True)
            path.write_text('unique')
        if variant == 'temporary':
            path = repo / 'TEMPORARY/unmanaged.txt'
            path.parent.mkdir()
            path.write_text('unmanaged')
        if variant == 'stale_main':
            (repo / 'CENTRAL/local-new.txt').write_text('new main')
            fixture._commit(repo, 'advance main')
            fixture._git(repo, 'push', 'origin', 'main')
        before = fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch')
        code, payload = normal(repo)
        RESULTS.append({'case': 8, 'variant': variant, 'exit': code, 'observed': payload,
                        'dispatch_unchanged': before == fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch')})

temporary, repo, base = fixture._repo()
with temporary:
    remote = Path(fixture._git(repo, 'remote', 'get-url', 'origin'))
    hook = remote / 'hooks/pre-receive'
    hook.write_text('#!/bin/sh\ncat >/dev/null\necho "fixture denies RUNNING push" >&2\nexit 1\n', encoding='utf-8', newline='\n')
    before = fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch')
    code, payload = normal(repo)
    state = fixture._git(repo, 'show', 'origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md')
    RESULTS.append({'case': 5, 'variant': 'remote_rejects_lock_push', 'normal_no_testmode': True,
                    'exit': code, 'observed': payload,
                    'dispatch_unchanged': before == fixture._git(repo, 'rev-parse', 'origin/gpt-dispatch'),
                    'remote_state_remains_ready': state.startswith('status: READY\n'),
                    'prevention_expected': 'STOP with no execution claim'})

finalizer_fixture = FinalizerArchitectureReviewStateTests()
temporary, repo, base = finalizer_fixture._fixture(include_route_metadata=True)
with temporary:
    path = repo / 'HISTORY/backup/orphan/unique.md'
    path.parent.mkdir(parents=True)
    path.write_text('unique fixture')
    result = finalizer_fixture._run_finalizer(repo)
    RESULTS.append({'case': 2, 'exit': result.returncode,
                    'terminal_complete': 'TERMINAL:COMPLETE' in result.stdout,
                    'orphan_preserved': path.exists(),
                    'status_after': finalizer_fixture._git(repo, 'status', '--porcelain'),
                    'limitation': 'Actual finalizer; existing fixture stubs terminal validator and remote CI/ACK, proving local readiness coverage only'})

output = ROOT / 'tools/.runtime/codex/postcheck_fixtures.json'
output.write_text(json.dumps(RESULTS, indent=2) + '\n', encoding='utf-8')
print(json.dumps(RESULTS))
