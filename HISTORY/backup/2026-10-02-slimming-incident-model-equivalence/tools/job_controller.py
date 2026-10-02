"""Pure lifecycle decisions for a dispatch that executes an approved Roadmap Job.

This tool has no scheduler, persistence, or authority of its own.  Its only
input authority is the dispatch scope and the already-approved Job envelope.
The executor records work-unit evidence separately and uses this decision to
avoid treating those internal checkpoints as control-plane terminals.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
import json
import math
import re
from pathlib import Path
from typing import Any


ROADMAP_JOB = "ROADMAP_JOB"
TASK = "TASK"
BLOCKER_EVIDENCE_FIELDS = (
    "blocked_prerequisite",
    "attempted_paths",
    "unattempted_paths",
    "required_evidence_to_unblock",
    "no_other_productive_path",
)
BLOCKER_EVIDENCE_HEADINGS = (
    "## Blocked prerequisite",
    "## Attempted in-envelope paths",
    "## Unattempted paths and disposition",
    "## Exact evidence needed to unblock",
    "## No other productive in-envelope path",
)


def controller_metadata() -> dict[str, Any]:
    """Describe the controller's deliberately narrow operating boundary."""
    return {
        "decision_envelope": ['CENTRAL/SPEC.md','CENTRAL/ROADMAP.md','CENTRAL/MAINLINE_AUTHORIZATION.json',
                              'CENTRAL/ACTIVE_JOB_CONTRACT.json','TASK_DELTA'],
        "background_service": False,
        "coordinator_planning": False,
    }


def _valid_blocker_evidence(evidence: Mapping[str, Any] | None) -> bool:
    if not evidence or not all(evidence.get(field) for field in BLOCKER_EVIDENCE_FIELDS):
        return False
    return isinstance(evidence["attempted_paths"], Sequence) and not isinstance(evidence["attempted_paths"], str) and isinstance(evidence["unattempted_paths"], Sequence) and not isinstance(evidence["unattempted_paths"], str)


def validate_blocker_evidence_text(text: str) -> bool:
    """Fail closed unless a Roadmap-Job blocker proves path exhaustion."""
    positions = [text.find(heading) for heading in BLOCKER_EVIDENCE_HEADINGS]
    if any(position < 0 for position in positions):
        return False
    ordered = sorted(zip(positions, BLOCKER_EVIDENCE_HEADINGS))
    for index, (position, heading) in enumerate(ordered):
        start = position + len(heading)
        end = ordered[index + 1][0] if index + 1 < len(ordered) else len(text)
        if not text[start:end].strip():
            return False
    return True


def _decision(outer_status: str, action: str, *, checkpoints: list[str] | None = None) -> dict[str, Any]:
    return {
        "outer_status": outer_status,
        "action": action,
        "terminal_ack_required": outer_status in {"COMPLETE", "BLOCKED", "FAILED"},
        "checkpoint_ids": checkpoints or [],
    }


def assess_job_progress(
    execution_scope: str,
    work_units: Sequence[Mapping[str, Any]],
    *,
    blocker_evidence: Mapping[str, Any] | None = None,
    reserved_user_decision: str | None = None,
    reserved_user_decisions: Sequence[str] = (),
    job_complete: bool = False,
) -> dict[str, Any]:
    """Return the single outer lifecycle action justified by internal evidence.

    A `ROADMAP_JOB` retains its outer RUNNING transaction through COMPLETE and
    recoverable BLOCKED_PATH checkpoints.  Only an explicit reserved decision,
    an all-paths-exhausted evidence matrix, or an actual Job conclusion can
    change the outer disposition.
    """
    if execution_scope not in {TASK, ROADMAP_JOB}:
        raise ValueError(f"unknown execution scope: {execution_scope}")
    if reserved_user_decision:
        if reserved_user_decision not in reserved_user_decisions:
            raise ValueError("pending decision is not reserved by the Job envelope")
        return _decision("PENDING", "REQUEST_USER_DECISION")

    checkpoints = [str(unit["work_unit_id"]) for unit in work_units if unit.get("status") == "COMPLETE"]
    blocked_paths = [unit for unit in work_units if unit.get("status") == "BLOCKED_PATH"]
    actionable_paths = [
        path
        for unit in blocked_paths
        for path in unit.get("remaining_authorized_paths", [])
    ]

    if execution_scope == TASK:
        if any(unit.get("status") == "COMPLETE" for unit in work_units):
            return _decision("COMPLETE", "TERMINALIZE", checkpoints=checkpoints)
        if blocked_paths and _valid_blocker_evidence(blocker_evidence):
            return _decision("BLOCKED", "TERMINALIZE", checkpoints=checkpoints)
        return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)

    if actionable_paths:
        return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)
    if blocked_paths and _valid_blocker_evidence(blocker_evidence):
        return _decision("BLOCKED", "TERMINALIZE", checkpoints=checkpoints)
    if job_complete:
        return _decision("COMPLETE", "TERMINALIZE", checkpoints=checkpoints)
    return _decision("RUNNING", "CONTINUE", checkpoints=checkpoints)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Job-scoped blocker evidence package.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    blocker = subparsers.add_parser("validate-blocker")
    blocker.add_argument("--evidence", type=Path, required=True)
    attempt = subparsers.add_parser('attempt', help='One durable guarded work-unit attempt; no scheduler')
    for name in ('repo','task','input-blob','thread','base','unit','root-cause','path'):
        attempt.add_argument('--'+name,required=True)
    attempt.add_argument('--plan',type=Path)
    args = parser.parse_args()

    if args.command == 'attempt':
        try:
            from tools.retry_guard import RemoteRetryStore
        except ModuleNotFoundError:
            from retry_guard import RemoteRetryStore
        store = RemoteRetryStore(args.repo,args.task,args.input_blob,args.thread,args.base)
        result = execute_guarded_attempt(store,args.unit,args.root_cause,args.path,
            plan=json.loads(args.plan.read_text(encoding='utf8')) if args.plan else None)
        print(json.dumps(result));return 0 if result['exit_code']==0 else 2

    if args.command == "validate-blocker":
        passed = args.evidence.is_file() and validate_blocker_evidence_text(args.evidence.read_text(encoding="utf-8"))
        print(json.dumps({"status": "PASS" if passed else "FAIL", "evidence": str(args.evidence)}))
        return 0 if passed else 2
    return 2


def execute_guarded_attempt(store,unit,root_cause,path,*,plan=None,runner=None):
    """Same entry for executor, supervisor and work-unit retries; no authority expansion."""
    try:
        from tools.retry_guard import initialize,reserve,record_result,inspect,after_exhaustion,RetryError
    except ModuleNotFoundError:
        from retry_guard import initialize,reserve,record_result,inspect,after_exhaustion,RetryError
    import subprocess,hashlib
    ledger=store.read()
    if ledger is None:
        if plan is None:raise RetryError('durable closed retry plan required; missing ledger never implies a fresh budget')
        ledger=store.publish(None,initialize(store.binding,plan))
    elif plan is not None and plan!=ledger['plan']:
        raise RetryError('cannot replace a durable plan or reset counters')
    state=inspect(ledger,unit,root_cause,path)
    if state['state']=='EXHAUSTED':
        next_action=after_exhaustion(ledger,unit,root_cause,path)
        if next_action['action']!='EXECUTE_ALTERNATIVE':return {'exit_code':2,'blocker':next_action}
        path=next_action['selected_path']
    updated,receipt=reserve(ledger,unit,root_cause,path)
    ledger=store.publish(ledger,updated)  # Verified durable reservation BEFORE command.
    if runner is None:
        def runner(argv):
            result=subprocess.run(argv,cwd=store.repo,capture_output=True,text=True,encoding='utf8',errors='replace')
            return result.returncode,result.stdout+result.stderr
    code,output=runner(receipt['argv'])
    evidence={'sha256':hashlib.sha256(output.encode()).hexdigest(),'summary':output[-1500:] or ('exit '+str(code))}
    ledger=store.publish(ledger,record_result(ledger,receipt,code,evidence))
    state=inspect(ledger,receipt['unit'],receipt['root'],receipt['path'])
    # A failed exhausted path continues an already-authorized alternative in the
    # same flow. It never repeats itself or silently returns a progress handoff.
    if state['state']=='EXHAUSTED':
        next_action=after_exhaustion(ledger,unit,root_cause,path)
        if next_action['action']=='EXECUTE_ALTERNATIVE':
            return execute_guarded_attempt(store,unit,root_cause,next_action['selected_path'],runner=runner)
        return {'exit_code':code,'receipt':receipt,'blocker':next_action}
    return {'exit_code':code,'receipt':receipt,'budget_state':state['state']}


def lawful_next_actions(state: Mapping[str, Any], authority: Mapping[str, Any],
                       actions: list[dict[str, Any]], seen_fingerprints=()) -> list[dict[str, Any]]:
    """Filter proposed deltas with the same deterministic guards as a READY task."""
    lawful = []
    seen = set(seen_fingerprints)
    for action in actions:
        if not isinstance(action, Mapping):
            continue
        if (action.get('job') != authority['job'] or action.get('prerequisites_met') is not True
            or action.get('task_id') in {None, state.get('task_id')}
            or not action.get('fingerprint') or action['fingerprint'] in seen
            or not action.get('goal') or not action.get('acceptance')
            or action.get('reserved_gate') or action.get('hard_constraint_violation')
            or action.get('closed_by_evidence')):
            continue
        guard_evidence = action.get('action_evidence', {})
        if not isinstance(guard_evidence, Mapping):
            continue
        decision = resolve_supervisor_action({**state, 'status':'READY'}, authority, guard_evidence)
        if decision['action'] == 'START_READY':
            lawful.append(action)
    return lawful


def resolve_supervisor_action(state: Mapping[str, Any], authority: Mapping[str, Any],
                              evidence: Mapping[str, Any]) -> dict[str, Any]:
    """Pure supervisor permission: same canonical input gives the same action for every host."""
    job=authority['job']
    candidate_only=bool(evidence.get('annual_deficits') or evidence.get('jackpot_dependence'))
    def result(action,reason,**extra):
        return {'action':action,'reason':reason,'notify_user':action=='USER_GATE',
                'writer_start_allowed':False,'canonical_ready_eligible':action=='START_READY','task_id':state.get('task_id'),
                'mainline_job':job,'evidence_pointers':evidence.get('evidence_pointers',[]),
                'fingerprint':evidence.get('fingerprint'),**extra}
    def disposition(action,reason,**extra):
        return result(action,reason,candidate_disposition='CANDIDATE_ONLY' if candidate_only else 'RESEARCH_ONLY',**extra)
    if state.get('mainline_job')!=job:
        return result('REJECT_CONFLICT','JOB_IDENTITY_MISMATCH')
    task_id=state.get('task_id')
    if not isinstance(task_id,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',task_id):
        return result('REJECT_CONFLICT','TASK_IDENTITY_MISSING')
    if state.get('expected_task_id',task_id)!=task_id:
        return result('REJECT_CONFLICT','TASK_IDENTITY_MISMATCH')
    if evidence.get('scope_expansion'):
        return result('USER_GATE','PROPOSED_SCOPE_EXPANSION')
    if evidence.get('active_conflicting_turn') or evidence.get('stale_host_turn') or evidence.get('stale_control'):
        return result('REJECT_CONFLICT','STALE_OR_CONFLICTING_HOST_CONTROL')
    for name in ('base_commit','input_hash'):
        if not state.get(name) or state[name]!=state.get('expected_'+name):
            return result('REJECT_CONFLICT','STALE_'+name.upper())
    if state.get('task_id')=='GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930':
        return result('REJECT_CONFLICT','SUPERSEDED_GOVAUTO1')
    if evidence.get('backward_refit'):
        return result('REJECT_CONFLICT','BACKWARD_REFIT_PROHIBITED')
    if evidence.get('retry_request') is not None:
        try:
            try:
                from tools.retry_guard import decode, retry_disposition
            except ModuleNotFoundError:
                from retry_guard import decode, retry_disposition
            retry_decision=retry_disposition(decode(state.get('retry_accounting_b64')),evidence['retry_request'])
            if retry_decision['action']=='EVIDENCE_BLOCKER':
                return result('BLOCKED_EXHAUSTED','WORK_PATH_RETRY_EXHAUSTED',retry=retry_decision)
            # Advisories never activate a writer or execute a retry. Continue
            # below through existing writer/manual/reserved gates.
        except (ValueError,KeyError,TypeError) as exc:
            return result('REJECT_CONFLICT','RETRY_ACCOUNTING_UNVERIFIED',detail=str(exc))
    requested_profile = evidence.get('requested_profile')
    if requested_profile is not None:
        # Runtime permission is actor/vendor-independent, using the same exact
        # unit/task guard as manual Codex routing. Recommendations never enter it.
        try:
            from tools.runtime_levels import routing_settings, manual_runtime_authorized
        except ModuleNotFoundError:
            from runtime_levels import routing_settings, manual_runtime_authorized
        settings = routing_settings(); PROFILES = settings['profiles']; NON_AUTOMATIC = settings['manual']
        if requested_profile not in PROFILES + NON_AUTOMATIC:
            return result('REJECT_CONFLICT', 'UNKNOWN_RUNTIME_PROFILE')
        if evidence.get('nonautomatic_runtime') and requested_profile not in NON_AUTOMATIC:
            return result('REJECT_CONFLICT', 'RUNTIME_PROFILE_CLASS_CONFLICT')
        if requested_profile in NON_AUTOMATIC and not manual_runtime_authorized(
                requested_profile, state.get('task_id'), evidence.get('work_unit_id'),
                evidence.get('user_runtime_authorization')):
            return result('USER_GATE', 'NONAUTOMATIC_RUNTIME_EXACT_UNIT_AUTHORITY_REQUIRED')
    for gate in ('primary_kpi_change','freeze_or_production','new_paid_source_or_credential',
                 'unique_evidence_deletion','irreversible_action','hard_guard_relaxation'):
        if evidence.get(gate):return result('USER_GATE',gate.upper())
    if evidence.get('nonautomatic_runtime') and requested_profile is None:
        return result('USER_GATE','NONAUTOMATIC_RUNTIME')
    if evidence.get('requested_job',job)!=job:
        return result('USER_GATE','CROSS_JOB_TRANSITION')
    if evidence.get('request_2026_outcomes') and not (
        job=='JOB6' and authority['authorization'].get('job6_authorized') is True
        and authority['authorization'].get('job6_open_user_authorized') is True):
        return result('USER_GATE','SEALED_2026_OR_OPENING_AUTHORITY_REQUIRED')
    holdings=evidence.get('active_holdings')
    if holdings is not None and job in {'JOB4','JOB4_5','JOB5','JOB6'}:
        if isinstance(holdings,bool) or not isinstance(holdings,int) or holdings<0:
            return result('REJECT_CONFLICT','INVALID_ACTIVE_HOLDINGS')
        if holdings>authority['spec']['maximum_active_holdings']:
            return result('REJECT_CONFLICT','HOLDINGS_HARD_CEILING')
    g=evidence.get('g_change_disposition')
    if g:
        if g=='G_DEFENSE_INFERIOR_REJECT':return result('REJECT_CONFLICT',g)
        if g=='G_DEFENSE_TRADEOFF_REQUIRES_USER':return result('USER_GATE',g)
        if g!='G_DEFENSE_EQUIVALENT_OR_BETTER' or evidence.get('g_validation_verified') is not True or (
            evidence.get('g_validation_years')!=authority['spec']['evaluation_years'] or
            not set(authority['spec']['g_validation_dimensions']).issubset(evidence.get('g_validation_dimensions',[]))):
            return result('REJECT_CONFLICT','G_MATCHED_DEFENSE_EVIDENCE_MISSING')
    if evidence.get('research_baseline_adoption') and evidence.get('evidence_dominant') is not True:
        return result('USER_GATE','UNRESOLVED_MATERIAL_RESEARCH_CHOICE')
    if (authority['job_rules'].get('material_return_degradation_requires_user') is True
        and evidence.get('material_return_degradation')):
        return result('USER_GATE','MATERIAL_RETURN_SACRIFICE')
    if not authority.get('job_active'):
        job_status=authority['pointer'].get('job_status')
        if job_status=='COMPLETE':
            return result('JOB_COMPLETE','RECORDED_JOB_COMPLETE')
        if job_status=='BLOCKED':
            return result('USER_GATE','BLOCKED_JOB_REARM_REQUIRES_USER')
        return result('REJECT_CONFLICT','JOB_ACTIVITY_POINTER_MISMATCH')
    exhausted=evidence.get('serious_paths_exhausted') is True
    if exhausted or evidence.get('job_objective_satisfied'):
        review=evidence.get('jev_completion_review',{})
        if (evidence.get('exhaustion_evidence_verified') is not True or
            review.get('verified') is not True or review.get('no_material_path') is not True):
            return result('REJECT_CONFLICT','EXHAUSTION_OR_COMPLETION_UNPROVEN')
        if lawful_next_actions(state, authority, evidence.get('next_actions', []), evidence.get('seen_fingerprints', [])):
            return result('REJECT_CONFLICT','MATERIAL_LAWFUL_PATH_REMAINS')
        floor=authority['job_rules'].get('completion_cagr_floor')
        if floor is not None:
            cagr=evidence.get('same_chain_cagr')
            if isinstance(cagr,bool) or not isinstance(cagr,(int,float)) or not math.isfinite(cagr):
                return result('REJECT_CONFLICT','MATCHED_SAME_CHAIN_CAGR_MISSING')
            if cagr<floor:return result('USER_GATE','JOB_COMPLETION_CAGR_FLOOR_UNMET')
        if evidence.get('job_objective_satisfied'):
            if evidence.get('full_period_evaluation_verified') is not True:
                return result('REJECT_CONFLICT','COMPLETION_EVALUATION_NOT_VERIFIED')
            if job in {'JOB4','JOB4_5','JOB5'}:
                wealth=evidence.get('same_chain_terminal_wealth')
                if isinstance(wealth,bool) or not isinstance(wealth,(int,float)) or not math.isfinite(wealth) or wealth<=0:
                    return result('REJECT_CONFLICT','MATCHED_SAME_CHAIN_TERMINAL_WEALTH_MISSING')
            if job=='JOB5' and evidence.get('aggregate_beats_benchmark') is not True:
                return result('USER_GATE','FINAL_AGGREGATE_BENCHMARK_FLOOR_UNMET')
            if candidate_only and job!='JOB4':return disposition('USER_GATE','FINALIZATION_DEFICIT_AFTER_EXHAUSTION')
            return disposition('JOB_COMPLETE','JOB_OBJECTIVE_SATISFIED')
        if candidate_only:return disposition('USER_GATE','UNRESOLVED_ANNUAL_OR_JACKPOT_TRADEOFF_AFTER_EXHAUSTION')
        return result('BLOCKED_EXHAUSTED','SERIOUS_LAWFUL_PATHS_EXHAUSTED')
    if evidence.get('external_pending') or evidence.get('ci_pending'):
        return result('WAIT_EXTERNAL_OR_CI','RECOVERABLE_EXTERNAL_WAIT')
    if state.get('status')=='RUNNING':
        if evidence.get('request_new_writer'):
            return result('REJECT_CONFLICT','OCCUPIED_RUNNING_LOCK')
        activity=state.get('executor_status','ACTIVE')
        if activity=='PENDING':
            return result('USER_GATE','RECORDED_RESERVED_USER_DECISION')
        if activity=='INTERRUPTED':
            try:
                from tools.host_execution_evidence import verify_execution
            except ModuleNotFoundError:
                from host_execution_evidence import verify_execution
            recovery=verify_execution(state,evidence.get('host_execution'))
            if recovery['decision']!='PASS':
                return result('WAIT_EXTERNAL_OR_CI','RECOVERY_NOT_VERIFIED',host_hold=recovery['reason'])
            return result('RESUME_INTERRUPTED','SAME_TASK_RECOVERY')
        if activity!='ACTIVE':
            return result('REJECT_CONFLICT','UNKNOWN_EXECUTOR_ACTIVITY')
        return disposition('MONITOR_RUNNING','EXISTING_EXECUTOR_CONTINUES',executor_permission='CONTINUE_LAWFUL_WORK')
    if state.get('status')=='READY':
        if evidence.get('request_new_writer'):
            try:
                from tools.host_execution_evidence import plan_delivery
            except ModuleNotFoundError:
                from host_execution_evidence import plan_delivery
            delivery=plan_delivery(state,evidence.get('host_execution'))
            return result('REJECT_CONFLICT' if delivery['action']=='REJECT_CONFLICT' else 'WAIT_EXTERNAL_OR_CI',
                          'HOST_WRITER_START_NOT_AUTHORIZED',host_hold=delivery.get('reason'))
        return disposition('START_READY','VALID_SAME_JOB_READY')
    if state.get('status') not in {'COMPLETE','BLOCKED','FAILED'}:
        return result('REJECT_CONFLICT','UNKNOWN_TASK_STATE')
    governance_classes = {'governance_audit','governance_repair','repository_cleanup',
                          'architecture_cleanup','architecture_review'}
    if task_id.startswith('GOV-') or state.get('task_class') in governance_classes:
        return result('USER_GATE','NEW_GOVERNANCE_TASK_REQUIRES_EXPLICIT_USER_COMMAND')
    if any(isinstance(a, Mapping) and (str(a.get('task_id','')).startswith('GOV-')
            or a.get('task_class') in governance_classes) for a in evidence.get('next_actions',[])):
        return result('USER_GATE','PROPOSED_SCOPE_EXPANSION')
    lawful=lawful_next_actions(state,authority,evidence.get('next_actions',[]),evidence.get('seen_fingerprints',[]))
    if not lawful:
        return result('REJECT_CONFLICT','NO_VERIFIED_LAWFUL_NEXT_ACTION')
    review=evidence.get('jev_review',{})
    if review.get('state') not in {'INVOKED','REUSED'} and not (
        review.get('state')=='SKIPPED' and review.get('skip_reason') in {'jev_unavailable','malformed_output'}):
        return result('REJECT_CONFLICT','MANDATORY_NEXT_TASK_JEV_REVIEW_MISSING')
    dispositions=review.get('dispositions',{})
    for action in lawful:
        typed=dispositions.get(action['task_id'])
        if typed=='CLOSED_BY_EVIDENCE' and action.get('closure_evidence_verified') is not True:
            return result('REJECT_CONFLICT','JEV_CLOSURE_NEEDS_DETERMINISTIC_CORROBORATION')
        if typed is not None and typed not in {'DO_NOW','DEFER','NO_ACTIONABLE_VALUE','CLOSED_BY_EVIDENCE'}:
            return result('REJECT_CONFLICT','INVALID_JEV_NEXT_TASK_DISPOSITION')
    selected=[a for a in lawful if dispositions.get(a['task_id']) in {None,'DO_NOW'}]
    if not selected:return result('REJECT_CONFLICT','NEXT_ACTION_ADVISORY_DEFERRED_NOT_EXHAUSTION')
    selected.sort(key=lambda a:(a.get('priority',0),a['fingerprint'],a['task_id']))
    return disposition('PUBLISH_NEXT_SAME_JOB_READY','LAWFUL_BOUNDED_CONTINUATION',next_action=selected[0])


if __name__ == "__main__":
    raise SystemExit(main())
