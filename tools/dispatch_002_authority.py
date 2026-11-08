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


def job5_transition_owners(root, fields, *, base, input_blob):
    """Project the two 002 owners for the bounded Job 4.5 to Job 5 transition."""
    current = load_effective_authority(root)
    if current["job"] != "JOB4_5" or fields.get("mainline_job") != "JOB5":
        raise ValueError("JOB_TRANSITION_NOT_ALLOWED")
    if (current["pointer"].get("job_status") != "COMPLETE"
            or current["authorization"].get("job4_5_complete") is not True):
        raise ValueError("JOB_TRANSITION_REQUIRES_COMPLETED_PREDECESSOR")
    if (fields.get("uses_2026_outcomes") != "false"
            or current["pointer"].get("uses_2026_outcomes") is not False
            or current["authorization"].get("uses_2026_outcomes") is not False):
        raise ValueError("JOB_TRANSITION_2026_SEALED")
    if fields.get("task_kind") not in _RESEARCH_KINDS:
        raise ValueError("JOB_TRANSITION_REQUIRES_RESEARCH_INPUT")
    task_id = fields["task_id"]
    authorization = dict(current["authorization"], mainline_job="JOB5", job5_authorized=True,
                         active_task_id=task_id, active_task_status="PUBLISHED")
    pointer = {key: value for key, value in current["pointer"].items()
               if key not in {"terminal_manifest", "terminal_evidence", "model_lifecycle_evidence",
                              "prior_terminal_reference"}}
    pointer.update(active_job="JOB5", mainline_job="JOB5", job_status="ACTIVE",
                   status="ACTIVE", task_id=task_id, base_commit=base,
                   roadmap_section="Job 5 - GIM Architecture Research",
                   current_task={"task_id": task_id, "status": "PUBLISHED",
                                 "dispatch_input_blob": input_blob})
    proposed = load_effective_authority(root, proposed_owners=(pointer, authorization))
    authorize_input(root, fields, authority=proposed)
    return {"CENTRAL/MAINLINE_AUTHORIZATION.json": authorization,
            "CENTRAL/ACTIVE_JOB_CONTRACT.json": pointer}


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


def attest_host_process(cli):
    """Get host provenance from the OS. Unsupported hosts have no trusted adapter."""
    if os.name != "nt":
        raise ValueError('BLOCKED_NATIVE_WRITER_PROCESS')
    import ctypes

    system = ctypes.create_unicode_buffer(32768)
    count = ctypes.windll.kernel32.GetSystemDirectoryW(system, len(system))
    if not 0 < count < len(system):
        raise ValueError('BLOCKED_NATIVE_WRITER_PROCESS')
    shell = Path(system.value, "WindowsPowerShell", "v1.0", "powershell.exe")
    query = (
        '$ErrorActionPreference="Stop"; '
        f'$p={os.getppid()}; '
        '$rows=@(for ($i=0; $i -lt 4 -and $p; $i++) { '
        '$r=Get-CimInstance Win32_Process -Filter "ProcessId=$p"; '
        '$path=$r.ExecutablePath; $p=$r.ParentProcessId; '
        '$s=if ($path) { Get-AuthenticodeSignature -LiteralPath $path }; '
        '$publisher=if ($s.SignerCertificate) { $s.SignerCertificate.GetNameInfo("SimpleName",$false) }; '
        '[pscustomobject]@{path=$path; valid=($s.Status -eq "Valid"); '
        'publisher=$publisher} }); '
        '$apps=@(Get-AppxPackage -Name OpenAI.Codex | '
        'Where-Object PackageFamilyName -eq "OpenAI.Codex_2p2nqsd0c76g0" | '
        'Select-Object -ExpandProperty InstallLocation); '
        '[pscustomobject]@{processes=$rows; packages=$apps} | ConvertTo-Json -Depth 4 -Compress'
    )
    # Only the in-process verifier can ask the OS for these facts. Neither
    # caller arguments nor saved receipts can supply an executable identity.
    try:
        env = {key: value for key, value in os.environ.items() if key.casefold() != "psmodulepath"}
        env["PSModulePath"] = str(shell.parent / "Modules")
        raw = subprocess.run([str(shell), '-NoProfile', '-NonInteractive', '-Command', query],
                             capture_output=True, check=True, timeout=20, env=env).stdout
        evidence = json.loads(raw)
        rows = evidence["processes"]
        packages = [Path(path).resolve() for path in evidence["packages"]]
        for runtime, host in zip(rows, rows[1:]):
            if (runtime.get("path") and host.get("path")
                    and Path(runtime["path"]).resolve() == cli.resolve()
                    and runtime["valid"] is True and host["valid"] is True
                    and runtime["publisher"] == host["publisher"] == "OpenAI OpCo, LLC"
                    and any(Path(host["path"]).resolve().is_relative_to(root) for root in packages)):
                return "windows-signed-desktop-package"
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        pass
    raise ValueError('BLOCKED_NATIVE_WRITER_PROCESS')


def verify_native_invocation(native, args, task_id):
    """Bind live process and same-turn tool evidence to the parsed transaction."""
    nonce = getattr(args, 'native_invocation', None)
    cli = os.environ.get('CODEX_APP_RUNTIME_CLI_PATH')
    tool_id = os.environ.get('CODEX_TOOL_CALL_ID', '')
    if (not cli or not Path(cli).is_absolute()
            or os.environ.get('CODEX_SESSION_ID') != native['thread_id']
            or os.environ.get('CODEX_THREAD_ID') != native['thread_id']
            or not re.fullmatch(r'exec-[0-9a-f-]{36}', tool_id)
            or not re.fullmatch(r'[0-9a-f]{32}', nonce or '') or getattr(args, 'native_task', None) != task_id):
        raise ValueError('BLOCKED_NATIVE_WRITER_INVOCATION')
    attestor = attest_host_process(Path(cli))
    tokens = (f'transaction {args.action}', f'--native-invocation {nonce}', f'--native-task {task_id}',
              f'--expect-main {args.expect_main}', f'--expect-input {args.expect_input}',
              f'--expect-state {args.expect_state}')
    active = False
    pending = {}
    seen = set()
    for row in journal_events(native['journal']):
        p = row['payload']
        if row['type'] == 'event_msg' and p.get('type') == 'task_started':
            active = p.get('turn_id') == native['turn_id']
            pending.clear()
            seen.clear()
        elif active and row['type'] == 'event_msg' and p.get('type') == 'task_complete':
            active = False
        elif active and row['type'] == 'response_item':
            kind = p.get('type')
            if kind == 'custom_tool_call' and p.get('name') == 'exec':
                call_id = p.get('call_id')
                if not call_id or call_id in seen:
                    raise ValueError('BLOCKED_NATIVE_WRITER_INVOCATION')
                seen.add(call_id)
                raw_input = p.get('input', '')
                opaque = isinstance(raw_input, str) and re.fullmatch(r'gAAAAA[A-Za-z0-9_-]{80,}={0,2}', raw_input)
                pending[call_id] = bool(opaque) or (
                    isinstance(raw_input, str) and all(x in raw_input for x in tokens))
            elif kind in {'function_call_output','custom_tool_call_output'}:
                pending.pop(p.get('call_id'), None)
    if not active or len(pending) != 1 or not all(pending.values()):
        raise ValueError('BLOCKED_NATIVE_WRITER_INVOCATION')
    return {"attestor": attestor, "journal_call_id": next(iter(pending)), "tool_call_id": tool_id}


def verify_exact_user_event(native, command, authority, reason, *, allow_response_item=False):
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', authority or ''):
        raise ValueError(reason)
    for row in journal_events(native['journal']):
        payload = row['payload']
        if row['type'] == 'event_msg' and payload.get('type') == 'user_message':
            message = payload.get('message')
            if not isinstance(message, str) or message.strip() != command:
                continue
        elif (allow_response_item and row['type'] == 'response_item'
              and payload.get('type') == 'message' and payload.get('role') == 'user'):
            content = payload.get('content')
            if (not isinstance(content, list) or len(content) != 1
                    or not isinstance(content[0], dict) or content[0].get('type') != 'input_text'):
                continue
            message = content[0].get('text')
            if message != command:
                continue
        else:
            continue
        if authority == 'sha256:' + hashlib.sha256(message.encode('utf8')).hexdigest():
            return
    raise ValueError(reason)


def verify_cancellation_authority(native, task_id, input_blob, authority):
    """An exact direct user event grants cancellation of this bound input."""
    verify_exact_user_event(native, f'cancel {task_id} {input_blob}', authority,
                            'EXACT_USER_CANCELLATION_REQUIRED')
