"""Translate 002's existing authority into an exact native task write envelope."""

import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess

try:
    from tools.dispatch_transaction import (Control, IDENTITY, INPUT_PATH, STATE_PATH, read_header,
                                              render_header, task_record)
    from tools.job_controller import _decision_json, resolve_supervisor_action
    from tools.job_authority import load_effective_authority, opening_2026_authorized
    from tools.runtime_levels import native_runtime, resolve_level
except ModuleNotFoundError:
    from dispatch_transaction import (Control, IDENTITY, INPUT_PATH, STATE_PATH, read_header,
                                       render_header, task_record)
    from job_controller import _decision_json, resolve_supervisor_action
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


def _project_transition(root, current, fields, *, base, input_blob, section):
    predecessor = current["job"].lower()
    if (current["pointer"].get("job_status") != "COMPLETE"
            or current["authorization"].get(predecessor + "_complete") is not True):
        raise ValueError("JOB_TRANSITION_REQUIRES_COMPLETED_PREDECESSOR")
    if (fields.get("uses_2026_outcomes") != "false"
            or current["pointer"].get("uses_2026_outcomes") is not False
            or current["authorization"].get("uses_2026_outcomes") is not False):
        raise ValueError("JOB_TRANSITION_2026_SEALED")
    if fields.get("task_kind") not in _RESEARCH_KINDS:
        raise ValueError("JOB_TRANSITION_REQUIRES_RESEARCH_INPUT")
    next_job, task_id = fields["mainline_job"], fields["task_id"]
    authorization = dict(current["authorization"], mainline_job=next_job,
                         active_task_id=task_id, active_task_status="PUBLISHED")
    authorization[next_job.lower() + "_authorized"] = True
    pointer = {key: value for key, value in current["pointer"].items()
               if key not in {"terminal_manifest", "terminal_evidence", "model_lifecycle_evidence",
                              "prior_terminal_reference"}}
    pointer.update(active_job=next_job, mainline_job=next_job, job_status="ACTIVE",
                   status="ACTIVE", task_id=task_id, base_commit=base, roadmap_section=section,
                   current_task={"task_id": task_id, "status": "PUBLISHED",
                                 "dispatch_input_blob": input_blob})
    proposed = load_effective_authority(root, proposed_owners=(pointer, authorization))
    authorize_input(root, fields, authority=proposed)
    return {"CENTRAL/MAINLINE_AUTHORIZATION.json": authorization,
            "CENTRAL/ACTIVE_JOB_CONTRACT.json": pointer}


def job5_transition_owners(root, fields, *, base, input_blob):
    """Keep the existing Job 4.5 to Job 5 owner projection."""
    current = load_effective_authority(root)
    if current["job"] != "JOB4_5" or fields.get("mainline_job") != "JOB5":
        raise ValueError("JOB_TRANSITION_NOT_ALLOWED")
    return _project_transition(root, current, fields, base=base, input_blob=input_blob,
                               section="Job 5 - GIM Architecture Research")


def job6_transition_owners(root, fields, *, base, input_blob):
    """Prepare the Job 6 owner projection; the transaction verifies the grant and stage evidence."""
    current = load_effective_authority(root)
    if current["job"] != "JOB5" or fields.get("mainline_job") != "JOB6":
        raise ValueError("JOB_TRANSITION_NOT_ALLOWED")
    return _project_transition(root, current, fields, base=base, input_blob=input_blob,
                               section="Job 6 - 2019 Attribution, Cross-Year Repair and New Alpha")


def _job5_terminal_source(git, main, closed):
    source = closed.state["completion_sha"]
    if git.git("merge-base", "--is-ancestor", source, main, optional=True) is None:
        raise ValueError("JOB_TRANSITION_SOURCE_NOT_ON_MAIN")
    accepted = git.read(source)
    fields = read_header(accepted.input_bytes)
    if fields.get("uses_2026_outcomes") != "false":
        raise ValueError("JOB_TRANSITION_2026_SEALED")
    if (fields.get("mainline_job") != "JOB5" or accepted.state["status"] != "RUNNING"
            or any(accepted.state[key] != closed.state[key] for key in IDENTITY)
            or accepted.task["accepted_at"] != closed.task["accepted_at"]
            or accepted.task_body != closed.task_body):
        raise ValueError("JOB_TRANSITION_SOURCE_TASK_MISMATCH")
    return source, fields


def verify_job5_transition_evidence(git, main, predecessor, *, ci_check):
    """Verify the recorded Job 5 decision and governed source before publishing Job 6."""
    owners = load_effective_authority(git.root)
    pointer = owners["pointer"]
    manifest_path = pointer.get("terminal_manifest")
    report_path = pointer.get("terminal_evidence")
    if (not manifest_path or not report_path
            or owners["authorization"].get("job5_completion_evidence") != manifest_path):
        raise ValueError("JOB_TRANSITION_STAGE_EVIDENCE_REQUIRED")
    try:
        write_scopes((manifest_path, report_path), git.root)
        package = _decision_json(git.file(main, manifest_path))
        receipt_path = package["jev_review_receipt"]
        write_scopes((receipt_path,), git.root)
        task_id = pointer["task_id"]
        if task_id == predecessor.state["task_id"]:
            stage = predecessor
        else:
            stage_raw = git.file(main, task_record(task_id))
            stage_head = read_header(stage_raw)
            stage_source = git.read(stage_head["completion_sha"])
            stage = Control.read(stage_source.input_bytes, render_header(stage_head), stage_raw)
        expected = dict(task_id=stage.state["task_id"], mainline_job="JOB5", status="COMPLETE",
                        authorized_input_blob=stage.state["input_blob_sha"],
                        base_commit=stage.state["base_commit"], executor_thread_id=stage.state["writer_thread_id"],
                        terminal_evidence=report_path)
        if (stage.state["status"] != "COMPLETE" or stage.state["task_id"] != task_id
                or pointer["base_commit"] != stage.state["base_commit"]
                or pointer["current_task"]["dispatch_input_blob"] != stage.state["input_blob_sha"]
                or package.get("job_complete") is not True or package.get("uses_2026_outcomes") is not False
                or any(package.get(key) != value for key, value in expected.items())):
            raise ValueError("stage binding differs")
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise ValueError("JOB_TRANSITION_STAGE_EVIDENCE_MISMATCH") from error

    sources = {}
    for closed in (stage, predecessor):
        source, fields = _job5_terminal_source(git, main, closed)
        sources.setdefault(source, closed.state["source_ci_run"])
        if sources[source] != closed.state["source_ci_run"]:
            raise ValueError("JOB_TRANSITION_EXACT_SOURCE_CI_REQUIRED")
        if closed is stage:
            stage_source = source
            stage_scopes = write_scopes(fields["scope_paths"].split(", "), git.root)
    try:
        paths = (manifest_path, report_path, receipt_path)
        assert_result_scope(stage_scopes, paths)
        if any(git.file(stage_source, path) != git.file(main, path) for path in paths):
            raise ValueError("stage review changed after source")
        if not git.file(stage_source, report_path).strip():
            raise ValueError("stage review is empty")
        receipt = _decision_json(git.file(stage_source, receipt_path))
        if (receipt.get("checkpoint") != "TERMINAL_UNRESOLVED_RISK" or receipt.get("state") != "INVOKED"
                or receipt.get("jev_invoked") is not True or not receipt.get("result")
                or receipt.get("skip_reason") is not None or receipt.get("transport_status") == "NOT_ATTEMPTED"
                or receipt.get("service_requests") == 0 or receipt.get("outbound_data_sent") is False):
            raise ValueError("stage Jev result missing")
        # Reassess the archived evidence with the existing Job gate. The
        # current COMPLETE pointer alone would only return RECORDED_JOB_COMPLETE.
        review_state = dict(stage.state, mainline_job="JOB5",
                            input_hash=expected["authorized_input_blob"],
                            expected_input_hash=package["authorized_input_blob"],
                            expected_base_commit=package["base_commit"])
        decision = resolve_supervisor_action(review_state, dict(owners, job_active=True),
                                             package["completion_review"])
        if (decision["action"], decision["reason"]) != ("JOB_COMPLETE", "JOB_OBJECTIVE_SATISFIED"):
            raise ValueError(decision["reason"])
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise ValueError("JOB_TRANSITION_STAGE_REVIEW_UNVERIFIED") from error

    for source, run in sources.items():
        result = ci_check(source, git, run_id=run)
        if result.get("status") != "PASS" or result.get("sha") != source or str(result.get("run_id")) != run:
            raise ValueError("JOB_TRANSITION_EXACT_SOURCE_CI_REQUIRED")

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
