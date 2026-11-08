"""Translate 002's existing authority into an exact native task write envelope."""

import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess

try:
    from tools.dispatch_transaction import INPUT_PATH, STATE_PATH, task_record
    from tools.job_authority import load_effective_authority, opening_2026_authorized
    from tools.runtime_levels import native_runtime, resolve_level
except ModuleNotFoundError:
    from dispatch_transaction import INPUT_PATH, STATE_PATH, task_record
    from job_authority import load_effective_authority, opening_2026_authorized
    from runtime_levels import native_runtime, resolve_level


_PROTECTED = (
    ".git", "initial_files", "history", "data/initials", "data/local",
    "tools/.runtime", "central/spec.md", "central/roadmap.md",
    "central/mainline_authorization.json", "central/active_job_contract.json",
    "model/latest_model.md", "model/architecture.md",
    INPUT_PATH.casefold(), STATE_PATH.casefold(),
)
_RESEARCH_KINDS = {"research", "optimize", "data_check", "validate", "profit_sum"}
_ALL_KINDS = _RESEARCH_KINDS | {"governance", "organize", "code", "cleanup"}


def _intersects(left, right):
    return left == right or left.startswith(right + "/") or right.startswith(left + "/")


def write_scopes(scopes, root):
    root = Path(root).resolve()
    if not isinstance(scopes, (list, tuple)) or not scopes:
        raise ValueError("EXACT_WRITE_SCOPES_REQUIRED")
    normalized = []
    for text in scopes:
        if not isinstance(text, str) or not text or "\\" in text or ":" in text:
            raise ValueError("INVALID_WRITE_SCOPE")
        relative = Path(text)
        if (relative.as_posix() != text or relative.is_absolute() or not relative.parts
                or ".." in relative.parts or any(part.endswith((".", " "))
                   or PureWindowsPath(part).is_reserved() or any(x in part for x in "*?[]")
                   for part in relative.parts)):
            raise ValueError("INVALID_WRITE_SCOPE")
        resolved = (root / relative).resolve()
        if not resolved.is_relative_to(root) or resolved.relative_to(root).as_posix() != text:
            raise ValueError("WRITE_SCOPE_ESCAPES_CHECKOUT")
        key = text.casefold()
        if any(_intersects(key, path) for path in _PROTECTED):
            raise ValueError("IMMUTABLE_OR_RESERVED_WRITE_SCOPE")
        normalized.append(text)
    if len(set(normalized)) != len(normalized):
        raise ValueError("DUPLICATE_WRITE_SCOPE")
    return normalized


def authorize_input(root, fields, *, authority=None):
    """Use the current composed Job owners. A task cannot authorize its own Job."""
    authority = load_effective_authority(Path(root)) if authority is None else authority
    job = authority["job"]
    if fields.get("mainline_job") != job:
        raise ValueError("JOB_AUTHORITY_MISMATCH")
    requested = fields.get("uses_2026_outcomes")
    if requested not in {"false", "true"}:
        raise ValueError("EXPLICIT_2026_DISPOSITION_REQUIRED")
    if requested == "true" and (
        not opening_2026_authorized(authority["spec"], job, authority["authorization"])
        or authority["pointer"].get("uses_2026_outcomes") is not True
        or authority["authorization"].get("uses_2026_outcomes") is not True
    ):
        raise ValueError("SEALED_2026_OR_OPENING_AUTHORITY_REQUIRED")
    kind = fields.get("task_kind")
    if kind not in _ALL_KINDS or not fields.get("user_authority"):
        raise ValueError("TASK_AUTHORITY_REQUIRED")
    work_class = fields.get("work_class", "")
    if work_class not in {"L1", "L2", "L3", "L4", "L5"}:
        raise ValueError("EXPLICIT_AUTOMATIC_WORK_CLASS_REQUIRED")
    scopes = write_scopes(fields.get("scope_paths", "").split(", "), root)
    task = task_record(fields.get("task_id"))
    if any(_intersects(scope.casefold(), task.casefold()) for scope in scopes):
        raise ValueError("TASK_RECORD_OWNED_BY_DISPATCH")
    research_scope = any(_intersects(scope.casefold(), prefix) for scope in scopes
                         if kind != 'governance' or scope != 'DATA/PROJECT_DATA_TRUST_POLICY.md'
                         for prefix in ('code', 'data', 'model'))
    if kind == "governance" and research_scope:
        raise ValueError("GOVERNANCE_CANNOT_WRITE_RESEARCH")
    if (kind in _RESEARCH_KINDS or research_scope) and not authority["job_active"]:
        raise ValueError("JOB_IS_NOT_ACTIVE")
    return scopes


def assert_result_scope(scopes, changes):
    for path in changes:
        if not any(path == scope or path.startswith(scope + "/") for scope in scopes):
            raise ValueError("UNDECLARED_RESULT_PATH:" + path)


def verify_native_writer(root, control, fields, *, thread):
    if not thread:
        raise ValueError("NATIVE_THREAD_REQUIRED")
    root = Path(root).resolve()
    checkout = root.as_posix()
    control._writer(thread, checkout)
    expected = resolve_level("LEVEL_" + fields["work_class"][1:], root)
    observed = native_runtime(thread, root)
    if (not expected["automatic"] or
            (expected["model"], expected["reasoning"]) != (observed["model"], observed["reasoning"])):
        raise ValueError("NATIVE_RUNTIME_MISMATCH")
    if not observed.get("turn_id"):
        raise ValueError("NATIVE_TURN_REQUIRED")
    return checkout, observed


def journal_events(path):
    with Path(path).open('rb') as stream:
        for line in stream:
            if line.endswith(b'\n'):
                yield json.loads(line)


def verify_native_invocation(native, args, task_id):
    """Bind the Writer mutation to the live desktop call and its process ancestry."""
    nonce = getattr(args, 'native_invocation', None)
    cli = os.environ.get('CODEX_APP_RUNTIME_CLI_PATH')
    if (os.name != 'nt' or not cli or os.environ.get('CODEX_SESSION_ID') != native['thread_id']
            or not re.fullmatch(r'exec-[0-9a-f-]{36}', os.environ.get('CODEX_TOOL_CALL_ID', ''))
            or not re.fullmatch(r'[0-9a-f]{32}', nonce or '') or getattr(args, 'native_task', None) != task_id):
        raise ValueError('BLOCKED_NATIVE_WRITER_INVOCATION')
    lineage = subprocess.check_output(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
        f'$p={os.getppid()}; for ($i=0; $i -lt 4 -and $p; $i++) {{ '
        '$r=Get-CimInstance Win32_Process -Filter "ProcessId=$p"; '
        '$r.ExecutablePath; $p=$r.ParentProcessId }'], text=True).splitlines()
    paths = [Path(p.strip()).resolve() for p in lineage if p.strip()]
    if not any(p == Path(cli).resolve() and p.name.casefold() == 'codex.exe'
               and paths[i+1].name.casefold() == 'chatgpt.exe' for i,p in enumerate(paths[:-1])):
        raise ValueError('BLOCKED_NATIVE_WRITER_PROCESS')
    tokens = (f'transaction {args.action}', f'--native-invocation {nonce}', f'--native-task {task_id}',
              f'--expect-main {args.expect_main}', f'--expect-input {args.expect_input}',
              f'--expect-state {args.expect_state}')
    active = False
    pending = set()
    for row in journal_events(native['journal']):
        p = row['payload']
        if row['type'] == 'event_msg' and p.get('type') == 'task_started':
            active = p.get('turn_id') == native['turn_id']
            pending.clear()
        elif active and row['type'] == 'event_msg' and p.get('type') == 'task_complete':
            active = False
        elif active and row['type'] == 'response_item':
            kind = p.get('type')
            if kind == 'custom_tool_call' and p.get('name') == 'exec' and all(x in p.get('input','') for x in tokens):
                pending.add(p['call_id'])
            elif kind in {'function_call_output','custom_tool_call_output'}:
                pending.discard(p.get('call_id'))
    if not active or len(pending) != 1:
        raise ValueError('BLOCKED_NATIVE_WRITER_INVOCATION')


def verify_cancellation_authority(native, task_id, input_blob, authority):
    """An exact direct user event grants cancellation of this bound input."""
    command = f'cancel {task_id} {input_blob}'
    for row in journal_events(native['journal']):
        p = row['payload']
        if row['type'] == 'event_msg' and p.get('type') == 'user_message':
            message = p.get('message','')
            if message.strip() == command and authority == 'sha256:' + hashlib.sha256(message.encode('utf8')).hexdigest():
                return
    raise ValueError('EXACT_USER_CANCELLATION_REQUIRED')
