"""Main-only dispatch transaction entry and one-time legacy predecessor check."""

import argparse
import json
import os
import re
from pathlib import Path

try:
    from tools.dispatch import integrate_subtask, prepare_native_call
    from tools.dispatch_002_authority import (authorize_input, assert_result_scope, job5_transition_owners,
                                              job6_transition_owners, verify_job5_transition_evidence,
                                              journal_events, verify_exact_user_event,
                                              verify_cancellation_authority, verify_native_invocation,
                                              verify_native_writer)
    from tools.dispatch_jev import reject_credentials
    from tools.dispatch_transaction import Control, GitDispatch, INPUT_PATH, STATE_PATH, OID, blob_id, read_header, task_record
    from tools.remote_governance_verification import classify_runs, fetch_runs, remote_repo
    from tools.runtime_levels import native_runtime
except ModuleNotFoundError:
    from dispatch import integrate_subtask, prepare_native_call
    from dispatch_002_authority import (authorize_input, assert_result_scope, job5_transition_owners,
                                       job6_transition_owners, verify_job5_transition_evidence,
                                       journal_events, verify_exact_user_event,
                                        verify_cancellation_authority, verify_native_invocation,
                                        verify_native_writer)
    from dispatch_jev import reject_credentials
    from dispatch_transaction import Control, GitDispatch, INPUT_PATH, STATE_PATH, OID, blob_id, read_header, task_record
    from remote_governance_verification import classify_runs, fetch_runs, remote_repo
    from runtime_levels import native_runtime


CUTOVER = "GOV-003-FULL-CUTOVER-NATIVE-20261108"
LEGACY_REF = "refs/heads/gpt-dispatch"
REPOSITORY = "WCDAI-0319/002_TW_Stock"
CUTOVER_SMOKE = "GOV-003-CUTOVER-SMOKE-NATIVE-20261108"
CUTOVER_LOCK = "fd54d89745cc1ae17e2516691872c0f82a7c32cf"
CUTOVER_INPUT = "6883c0c53b93952ac4cfd4de2a4a4d892df5f29e"
CUTOVER_BASE = "ccecaa26e2404ec3515a766a215cb7323f896947"
CUTOVER_WRITER = "01a1b5d3-f1d0-7ca3-b783-211ef8016b86"
CUTOVER_CHECKOUT = "C:/Users/User/Desktop/OPEN_AI/TW_Stock_002_Gov"


def require_cutover_smoke(fields, writer, checkout):
    expected = {
        "task_id": CUTOVER_SMOKE, "mainline_job": "JOB4_5", "task_kind": "governance",
        "uses_2026_outcomes": "false", "work_class": "L4", "user_authority": CUTOVER_INPUT,
        "scope_paths": f"RESULTS/{CUTOVER_SMOKE}/REPORT.md",
    }
    if (any(fields.get(key) != value for key, value in expected.items())
            or writer != CUTOVER_WRITER or checkout != CUTOVER_CHECKOUT):
        raise ValueError("CUTOVER_SMOKE_BINDING_MISMATCH")


def _prepared_call_output(output, call):
    """Match the preparation actually emitted by the desktop tool in this turn."""
    if not isinstance(output, list):
        return False
    for item in output:
        if item.get('type') != 'input_text':
            continue
        try:
            value = json.loads(item.get('text', ''))
            if isinstance(value, dict) and 'output' in value:
                if value.get('exit_code') != 0:
                    continue
                value = json.loads(value['output'])
        except (TypeError, ValueError):
            continue
        if (isinstance(value, dict) and value.get('arguments') == call['arguments']
                and value.get('call_sha256') == call['native_call_sha256']):
            return True
    return False


def verify_smoke_host_call(journal, turn, preparation_id, spawn_id, call, response):
    """Correlate same-turn preparation and real spawn/result through native call IDs."""
    selected = []
    active = False
    for row in journal_events(journal):
        item = row['payload']
        kind = item.get('type')
        if row['type'] == 'event_msg' and kind == 'task_started':
            active = item.get('turn_id') == turn
        elif row['type'] == 'event_msg' and kind == 'task_complete':
            active = False
        elif active and row['type'] == 'response_item' and item.get('call_id') in {preparation_id, spawn_id}:
            selected.append(item)
    if [(r.get('call_id'), r.get('type')) for r in selected] != [
            (preparation_id, 'custom_tool_call'), (preparation_id, 'custom_tool_call_output'),
            (spawn_id, 'function_call'), (spawn_id, 'function_call_output')]:
        raise ValueError('CUTOVER_SMOKE_HOST_CALL_SEQUENCE_MISMATCH')
    prepare, prepared, spawn, result = selected
    if prepare.get('name') != 'exec' or not _prepared_call_output(prepared.get('output'), call):
        raise ValueError('CUTOVER_SMOKE_PREPARED_ARGUMENTS_MISMATCH')
    if spawn.get('namespace') != 'collaboration' or spawn.get('name') != 'spawn_agent':
        raise ValueError('CUTOVER_SMOKE_HOST_CALL_MISMATCH')
    actual = json.loads(spawn['arguments'])
    expected = call['arguments']
    # The desktop persists the message as an opaque token on this host. The
    # exact preparation output owns the message bytes, while the journal still
    # independently binds the actual call, visible arguments and real response.
    message = actual.pop('message', None)
    visible = {k: v for k, v in expected.items() if k != 'message'}
    if (actual != visible or (message != expected['message'] and
            (not isinstance(message, str) or not re.fullmatch(r'gAAAAA[A-Za-z0-9_-]{80,}={0,2}', message)))
            or json.loads(result['output']) != response):
        raise ValueError('CUTOVER_SMOKE_HOST_CALL_MISMATCH')


def verify_smoke_source(git, commit, writer):
    report_path = f"RESULTS/{CUTOVER_SMOKE}/REPORT.md"
    report = git.file(commit, report_path).decode('utf8')
    matches = re.findall(r'^```native-smoke\r?\n(.*?)\r?\n```\r?$', report, flags=re.M|re.S)
    if len(matches) != 1:
        raise ValueError('CUTOVER_SMOKE_NATIVE_RECEIPT_REQUIRED')
    saved = json.loads(matches[0])
    packet, call, receipt = (saved[key] for key in ('packet', 'call', 'receipt'))
    running = git.oid('rev-parse', commit+'^')
    admitted = git.read(running)
    published = git.read(git.oid('rev-parse', running+'^'))
    input_blob, state_blob = git.pair(running)
    if (packet.get('admitted_control') != {'main':running,'input_blob':input_blob,'state_blob':state_blob}
            or admitted.state['task_id'] != CUTOVER_SMOKE or published.state['task_id'] != CUTOVER_SMOKE
            or admitted.state['status'] != 'RUNNING' or published.state['status'] != 'PUBLISHED'
            or admitted.input_bytes != published.input_bytes):
        raise ValueError('CUTOVER_SMOKE_ADMISSION_BINDING_MISMATCH')
    if (packet['task_id'] != CUTOVER_SMOKE or packet['read_scopes'] != [STATE_PATH]
            or packet['write_scopes'] or not packet['delegation_triggers']['different_requested_configuration']
            or call['native_tool'] != 'collaboration.spawn_agent'):
        raise ValueError('CUTOVER_SMOKE_CHILD_SCOPE_MISMATCH')
    child = native_runtime(saved['child_thread_id'], git.root)
    if (child['turn_id'] != saved['child_turn_id'] or child['thread_id'] == writer['thread_id']
            or (child['model'], child['reasoning']) == (writer['model'], writer['reasoning'])):
        raise ValueError('CUTOVER_SMOKE_CHILD_RUNTIME_MISMATCH')
    header = next(journal_events(child['journal']))['payload']
    child_path = header['source']['subagent']['thread_spawn']
    if (header['parent_thread_id'] != writer['thread_id'] or child_path['parent_thread_id'] != writer['thread_id']
            or child_path['depth'] != 1 or child_path['agent_path'] != receipt['agent_id']):
        raise ValueError('CUTOVER_SMOKE_CHILD_LINEAGE_MISMATCH')
    if prepare_native_call(packet, saved['host_schema']) != call:
        raise ValueError('CUTOVER_SMOKE_PREPARED_ARGUMENTS_MISMATCH')
    verify_smoke_host_call(writer['journal'], admitted.task['native_turn_id'], saved['preparation_call_id'],
                           saved['host_call_id'], call, receipt['native_response'])
    completions = [row['payload'] for row in journal_events(child['journal']) if row['type'] == 'event_msg'
                   and row['payload'].get('type') == 'task_complete' and row['payload'].get('turn_id') == child['turn_id']]
    if len(completions) != 1:
        raise ValueError('CUTOVER_SMOKE_HOST_COMPLETION_REQUIRED')
    native_report = completions[0].get('last_agent_message') or completions[0].get('last_message')
    event = {'type':'FINAL_ANSWER','sender':receipt['agent_id'],'payload':native_report,'turn_id':child['turn_id']}
    literal = f'status=RUNNING task_id={CUTOVER_SMOKE} head={running} state={state_blob}'
    if (receipt['completion_event'] != event or receipt['report'] != native_report
            or native_report.strip() != literal
            or receipt['runtime_observation'] != {'source':'host_tool_result','model':child['model'],
               'effort':child['reasoning'],'evidence_ref':f"native-turn/{child['thread_id']}/{child['turn_id']}"}):
        raise ValueError('CUTOVER_SMOKE_NATIVE_OBSERVATION_MISMATCH')
    checked = integrate_subtask(packet, receipt, native_call=call)
    event_hash = checked['completion_event_sha256']
    if not checked['completion_verified'] or not event_hash or saved['completion_event_sha256'] != event_hash:
        raise ValueError('CUTOVER_SMOKE_EVENT_IDENTITY_MISMATCH')
    try:
        integrate_subtask(packet, receipt, native_call=call, consumed_events=[event_hash])
    except ValueError as error:
        if str(error) != 'NATIVE_COMPLETION_DUPLICATE':
            raise
    else:
        raise ValueError('CUTOVER_SMOKE_DUPLICATE_REJECTION_REQUIRED')
    if saved.get('duplicate_rejection') != 'NATIVE_COMPLETION_DUPLICATE':
        raise ValueError('CUTOVER_SMOKE_DUPLICATE_RECEIPT_REQUIRED')
    if f'Native smoke event: {event_hash} ({report_path})'.encode() not in git.read(commit).task_body.splitlines():
        raise ValueError('CUTOVER_SMOKE_TASK_EVIDENCE_REQUIRED')


def exact_ci(sha, git, *, run_id=None):
    if not OID.fullmatch(sha or ""):
        raise ValueError("EXACT_SOURCE_SHA_REQUIRED")
    url = git.git("remote", "get-url", "origin").decode("utf-8").strip()
    if url not in {f"https://github.com/{REPOSITORY}.git", f"https://github.com/{REPOSITORY}",
                   f"git@github.com:{REPOSITORY}.git"}:
        raise ValueError("CI_REPOSITORY_MISMATCH")
    runs = fetch_runs(REPOSITORY, "governance.yml", sha)
    if run_id is not None:
        runs = [run for run in runs if str(run.get("id")) == run_id]
    verdict = classify_runs(runs, sha, "main")
    if verdict["status"] != "PASS":
        raise ValueError(verdict["reason"])
    return {**verdict, "sha": sha}


def _predecessor(git, main, initial, *, ci_check=exact_ci):
    """The old branch is read once, only while main still has the cutover anchor."""
    if initial.get("task_id") != CUTOVER:
        raise ValueError("FOREIGN_CUTOVER_ANCHOR")
    if initial.get("legacy_lock") != CUTOVER_LOCK or initial.get("legacy_input_blob") != CUTOVER_INPUT:
        raise ValueError("CUTOVER_LINEAGE_REQUIRED")
    advertised = git.git("ls-remote", "--exit-code", "origin", LEGACY_REF).decode("ascii").strip().split("\t")
    if len(advertised) != 2 or advertised[1] != LEGACY_REF or not OID.fullmatch(advertised[0]):
        raise ValueError("LEGACY_RETIREMENT_UNAVAILABLE")
    retired = advertised[0]
    git.git("fetch", "--no-tags", "origin", retired)
    terminal = read_header(git.file(retired, STATE_PATH))
    path = f"RESULTS/{CUTOVER}.json"
    plan_path = f"TEMPORARY/{CUTOVER}/execution-plan.json"
    ingress_path = f"DATA/Download/{CUTOVER}.md"
    if (terminal.get("task_id") != CUTOVER or terminal.get("status") != "COMPLETE"
            or terminal.get("execution_plan_terminal_reference") != f"{main}:{path}#execution_plan"
            or terminal.get("execution_plan_path")
            or any(git.git("cat-file", "-e", f"{retired}:{name}", optional=True) is not None
                   for name in (plan_path, ingress_path))):
        raise ValueError("LEGACY_EXACT_RETIREMENT_REQUIRED")
    ack = git.oid("rev-parse", f"{retired}^")
    running = git.oid("rev-parse", f"{ack}^")
    retired_paths = set(git.git("diff", "--name-only", ack, retired).decode("utf8").splitlines())
    if retired_paths != {STATE_PATH, plan_path}:
        raise ValueError("LEGACY_RETIREMENT_DELTA_MISMATCH")
    ack_state = read_header(git.file(ack, STATE_PATH))
    before = read_header(git.file(running, STATE_PATH))
    lock = initial["legacy_lock"]
    if (ack_state.get("status") != "COMPLETE" or ack_state.get("task_id") != CUTOVER
            or ack_state.get("execution_plan_path") != plan_path
            or before.get("task_id") != CUTOVER or before.get("status") != "RUNNING"
            or before.get("running_input_blob") != CUTOVER_INPUT
            or before.get("running_main_base") != CUTOVER_BASE
            or before.get("executor_thread_id") != CUTOVER_WRITER
            or before.get("execution_checkout") != CUTOVER_CHECKOUT
            or before.get("target_repo") != REPOSITORY
            or git.pair(running)[0] != CUTOVER_INPUT
            or git.git("merge-base", "--is-ancestor", lock, running, optional=True) is None):
        raise ValueError("LEGACY_ACK_LINEAGE_MISMATCH")
    ack_paths = set(git.git("diff", "--name-only", running, ack).decode("utf8").splitlines())
    ready = git.file(running, INPUT_PATH)
    complete_input = re.sub(rb"(?m)^status: READY$", b"status: COMPLETE", ready, count=1)
    if (ack_paths != {INPUT_PATH, STATE_PATH, ingress_path} or complete_input == ready
            or git.file(ack, INPUT_PATH) != complete_input):
        raise ValueError("LEGACY_ACK_INPUT_OR_DELTA_MISMATCH")
    manifest = json.loads(git.file(main, path))
    if (manifest.get("task_id") != CUTOVER or manifest.get("status") != "COMPLETE"
            or manifest.get("original_lock_commit") != lock
            or manifest.get("authorized_input_blob") != CUTOVER_INPUT
            or manifest.get("base_commit") != CUTOVER_BASE
            or manifest.get("executor_thread_id") != CUTOVER_WRITER):
        raise ValueError("LEGACY_TERMINAL_MANIFEST_MISMATCH")
    ci = ci_check(main, git)
    if ci.get("status") != "PASS" or ci.get("sha") != main or not ci.get("run_id"):
        raise ValueError("LEGACY_EXACT_SOURCE_CI_REQUIRED")
    if git.git("ls-remote", "--exit-code", "origin", LEGACY_REF).decode("ascii").strip() != f"{retired}\t{LEGACY_REF}":
        raise ValueError("LEGACY_RETIREMENT_CHANGED")


def _read_current(git, main, pair):
    if git.pair(main) != pair:
        raise ValueError("STALE_BLOB")
    state = read_header(git.file(main, STATE_PATH))
    if state.get("status") == "CUTOVER_STAGED":
        if state.get("input_blob_sha") != pair[0]:
            raise ValueError("CUTOVER_INPUT_CHANGED")
        return state
    return git.read(main, expected_pair=pair)


def retry_accounting(control, action, step, cause, outcome=None):
    """Reserve before execution and consume attempts on the same TASK only."""
    if control.state["status"] != "RUNNING" or not all(
        re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", value or "") for value in (step, cause)
    ):
        raise ValueError("RETRY_EXACT_RUNNING_STEP_CAUSE_REQUIRED")
    ledger = json.loads(control.task.get("bounded_retries", "{}"))
    key = step + ":" + cause
    row = ledger.get(key, {"attempts": 0, "outcome": "NEW"})
    if action == "reserve-retry":
        if row["outcome"] not in {"NEW", "FAILED"} or row["attempts"] >= 3:
            raise ValueError("RETRY_BUDGET_OR_PRIOR_OUTCOME_BLOCKED")
        row = {"attempts": row["attempts"] + 1, "outcome": "RESERVED"}
    else:
        if row["outcome"] != "RESERVED" or outcome not in {"PASS", "FAILED", "DENIED", "UNKNOWN"}:
            raise ValueError("RETRY_RESERVATION_OR_OUTCOME_INVALID")
        row = {"attempts": row["attempts"], "outcome": outcome}
    ledger[key] = row
    return control._update("RUNNING", task_only={"bounded_retries": json.dumps(ledger, separators=(",", ":"))})


def transact(args, *, ci_check=exact_ci):
    git = GitDispatch(args.repo)
    if args.action == "status":
        main = git.snapshot()
        pair = git.pair(main)
        result = _read_current(git, main, pair)
        state = result.state if isinstance(result, Control) else result
        return {"status": state["status"], "main": main, "input_blob": pair[0], "state_blob": pair[1],
                "task_id": state["task_id"]}
    if args.action == "sync":
        main = git.snapshot(args.expect_main)
        if git.git("--no-optional-locks", "status", "--porcelain=v1", "--untracked-files=all"):
            raise ValueError("SYNC_REQUIRES_CLEAN_CHECKOUT")
        git.git("merge", "--ff-only", main)
        return {"status": "SYNCED", "main": main}
    if not all(OID.fullmatch(x or "") for x in (args.expect_main, args.expect_input, args.expect_state)):
        raise ValueError("EXPECTED_MAIN_AND_TWO_BLOBS_REQUIRED")
    main = git.snapshot(args.expect_main)
    current = _read_current(git, main, (args.expect_input, args.expect_state))
    if args.action not in {"source", "native-probe"}:
        git.verify_clean_writer(main)
    owner_files = None
    if args.action in {"publish", "transition"}:
        raw = args.input.read_bytes()
        fields = read_header(raw)
        reject_credentials(raw.decode("utf-8"))
        missing = [key for key in ("expected_deliverable", "roadmap_alignment")
                   if not fields.get(key, "").strip()]
        if missing:
            raise ValueError("ROADMAP_ALIGNMENT_FIELDS_REQUIRED:" + ",".join(missing))
        if args.action == "publish":
            authorize_input(git.root, fields)
        task_id = fields["task_id"]
        if isinstance(current, Control):
            if current.state["task_id"] == CUTOVER_SMOKE and current.state["status"] != "COMPLETE":
                raise ValueError("CUTOVER_SMOKE_COMPLETION_REQUIRED")
            if not current.can_replace(task_id):
                raise ValueError("PUBLISHED_INPUT_IMMUTABLE")
        else:
            if args.action == "transition":
                raise ValueError("JOB_TRANSITION_REQUIRES_NATIVE_PREDECESSOR")
            require_cutover_smoke(fields, args.writer, args.checkout)
            _predecessor(git, main, current, ci_check=ci_check)
        if git.task_already_exists(main, task_id):
            raise ValueError("TASK_ID_ALREADY_USED")
        if ((args.checkout or args.action == "transition")
                and (not args.checkout or not Path(args.checkout).is_absolute()
                     or Path(args.checkout).as_posix() != args.checkout)):
            raise ValueError("EXACT_CHECKOUT_REQUIRED")
        checkout = args.checkout if not isinstance(current, Control) else None
        next_control = Control.publish(raw, writer=args.writer, checkout=checkout, base=main)
        if args.action == "transition":
            if current.state["status"] != "COMPLETE":
                raise ValueError("JOB_TRANSITION_REQUIRES_COMPLETED_PREDECESSOR")
            next_blob = next_control.state["input_blob_sha"]
            next_job = fields.get("mainline_job")
            if next_job == "JOB6":
                projected = job6_transition_owners(git.root, fields, base=main, input_blob=next_blob)
                from_job = "JOB5"
                if args.writer != current.state["writer_thread_id"]:
                    raise ValueError("WRITER_IDENTITY_MISMATCH")
            else:
                projected = job5_transition_owners(git.root, fields, base=main, input_blob=next_blob)
                from_job = "JOB4_5"
            thread = os.environ.get("CODEX_THREAD_ID")
            if not thread:
                raise ValueError("NATIVE_THREAD_REQUIRED")
            native = native_runtime(thread, git.root)
            verify_native_invocation(native, args, task_id)
            grant = (f"transition {from_job} {next_job} {main} {args.expect_input} {args.expect_state} "
                     f"{next_blob} {args.writer} {args.checkout}")
            verify_exact_user_event(native, grant, args.authority, "EXACT_USER_TRANSITION_REQUIRED",
                                    allow_response_item=True)
            if from_job == "JOB5":
                verify_job5_transition_evidence(git, main, current, ci_check=ci_check)
            owner_files = {path: (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
                           for path, value in projected.items()}
            next_control = next_control._update("PUBLISHED", task_only={
                "job_transition_from": from_job, "job_transition_authority": args.authority})
    else:
        if not isinstance(current, Control):
            raise ValueError("NATIVE_DISPATCH_NOT_ENABLED")
        task_id = current.state["task_id"]
        fields = read_header(current.input_bytes)
        scopes = authorize_input(git.root, fields)
        writer = os.environ.get("CODEX_THREAD_ID")
        native = None
        if current.state.get("execution_checkout"):
            checkout, native = verify_native_writer(git.root, current, fields, thread=writer)
            proof = verify_native_invocation(native, args, task_id)
        else:
            checkout = git.root.as_posix()
            current._writer(writer, checkout)
        if args.action == "native-probe":
            if native is None:
                return {"status": "WRITER_MATCH", "task_id": task_id, "main": main, "writer": writer}
            return {"status": "NATIVE_PROBE_PASS", "task_id": task_id, "main": main,
                    "input_blob": args.expect_input, "state_blob": args.expect_state,
                    "writer": writer, "turn": native["turn_id"],
                    "invocation": args.native_invocation, **proof}
        if args.action == "admit":
            next_control = current.admit(writer, checkout, native["turn_id"] if native else None)
        elif args.action in {"interrupt", "pending", "continue"}:
            status = {"interrupt": "INTERRUPTED", "pending": "PENDING", "continue": "RUNNING"}[args.action]
            next_control = current.activity(status, writer, checkout, args.reason)
        elif args.action in {"reserve-retry", "settle-retry"}:
            next_control = retry_accounting(current, args.action, args.step, args.cause, args.outcome)
        elif args.action == "source":
            if current.state["status"] != "RUNNING":
                raise ValueError("SOURCE_REQUIRES_RUNNING")
            candidate = git.oid("rev-parse", "HEAD")
            git.verify_clean_writer(candidate)
            files = git.git("diff-tree", "--no-commit-id", "--name-only", "--no-renames", "-r", "-z",
                            main, candidate).decode("utf-8").rstrip("\0").split("\0")
            if files == [""]:
                raise ValueError("EMPTY_SOURCE_DIFF")
            record = task_record(task_id)
            if record in files:
                staged = git.read(candidate, expected_pair=(args.expect_input, args.expect_state))
                if staged.task != current.task:
                    raise ValueError("TASK_RECORD_IDENTITY_CHANGED")
                files.remove(record)
            assert_result_scope(scopes, files)
            if task_id == CUTOVER_SMOKE:
                verify_smoke_source(git, candidate, native)
            git.push_exact(candidate, main)
            return {"status": "SOURCE_PUBLISHED", "main": candidate, "task_id": task_id}
        else:
            reject_credentials([args.stop, args.authority])
            if native and args.stop != f"native-writer-turn/{native['turn_id']}":
                raise ValueError('EXACT_NATIVE_WRITER_STOP_REQUIRED')
            if args.action == "complete":
                if task_id == CUTOVER_SMOKE and args.source != main:
                    raise ValueError("CUTOVER_SMOKE_SOURCE_NOT_CURRENT")
                if not OID.fullmatch(args.source or "") or git.git(
                        "merge-base", "--is-ancestor", args.source, main, optional=True) is None:
                    raise ValueError("EXACT_SOURCE_NOT_ON_MAIN")
                source_state = git.read(args.source)
                if source_state.state != current.state or source_state.task_body != current.task_body:
                    raise ValueError("SOURCE_TASK_STATE_MISMATCH")
                changed = git.git('diff', '--name-only', '-z', args.source, main).decode('utf8').rstrip('\0').split('\0')
                if set(changed)-{'', task_record(task_id)}:
                    raise ValueError('SOURCE_RESULT_TREE_CHANGED')
                if task_id == CUTOVER_SMOKE:
                    verify_smoke_source(git, args.source, native)
                ci = ci_check(args.source, git)
                next_control = current.close("COMPLETE", writer, checkout, stop=args.stop,
                                             source=args.source, ci=ci)
            else:
                verify_cancellation_authority(native or native_runtime(writer, git.root), task_id,
                                              current.state['input_blob_sha'], args.authority)
                next_control = current.close("CANCELLED", writer, checkout, stop=args.stop,
                                             cancellation_authority=args.authority)
    commit = git.publish_control(main, next_control, f"dispatch {args.action} {task_id} [skip ci]",
                                 owner_files=owner_files)
    return {"status": next_control.state["status"], "main": commit, "task_id": task_id,
            "input_blob": next_control.state["input_blob_sha"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["status", "sync", "publish", "transition", "native-probe", "admit", "interrupt",
                                          "pending", "continue", "source", "complete", "cancel",
                                          "reserve-retry", "settle-retry"])
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    for field in ("expect-main", "expect-input", "expect-state", "writer", "checkout", "reason",
                  "stop", "source", "authority", "step", "cause", "outcome", "native-invocation", "native-task"):
        parser.add_argument("--" + field)
    parser.add_argument("--input", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action in {"publish", "transition"} and (not args.input or not args.writer):
            raise ValueError("PUBLICATION_INPUT_AND_WRITER_REQUIRED")
        print(json.dumps(transact(args), ensure_ascii=True))
        return 0
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print(json.dumps({"status": "STOP", "reason": str(exc)}, ensure_ascii=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
