"""Deterministic work-unit runtime and reuse-first routing over the Jev checkpoint seam.

This is a deterministic library consumed by Execution Planner in orchestrated mode.
It records a decision; it never creates an agent or changes job authority.
The caller must verify actual runtime handle availability before dispatch.
"""

from __future__ import annotations

from dataclasses import dataclass
import fnmatch
from typing import Any, Mapping, Sequence

try:
    from tools.jev_checkpoints import ADVISER, CheckpointError, evaluate_checkpoint
except ModuleNotFoundError:
    from jev_checkpoints import ADVISER, CheckpointError, evaluate_checkpoint


try:
    from tools.runtime_levels import routing_settings, manual_runtime_authorized as _manual_authorized
except ModuleNotFoundError:
    from runtime_levels import routing_settings, manual_runtime_authorized as _manual_authorized

# Compatibility exports are derived views, never independent routing owners.
_settings = routing_settings()
PROFILES = _settings['profiles']
NON_AUTOMATIC = _settings['manual']
PROFILE_DETAILS = _settings['details']
TASK_FLOORS = _settings['task_floors']
NEW_AGENT_REASONS = {"independent_domain", "independent_review", "intentional_reset", "prior_unavailable", "prior_failed", "prior_untrustworthy"}


@dataclass(frozen=True)
class WorkUnit:
    work_unit_id: str
    parent_task_id: str
    goal: str
    task_type: str
    complexity: str = "bounded"
    semantic_ambiguity: bool = False
    interaction_depth: int = 1
    governance_risk: bool = False
    evidence_conflict: bool = False
    dependencies: tuple[str, ...] = ()
    escalation_triggers: tuple[str, ...] = ()
    lineage: str = ""
    domain: str = ""
    scope_paths: tuple[str, ...] = ()
    parallel_with: tuple[str, ...] = ()
    read_paths: tuple[str, ...] = ()
    shared_state: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReuseHandle:
    handle: str
    lineage: str
    domain: str
    available: bool = True
    trustworthy: bool = True


def minimum_floor(unit: WorkUnit, root=None) -> tuple[str, list[str]]:
    settings = routing_settings(root) if root else routing_settings()
    TASK_FLOORS = settings['task_floors']; PROFILES = settings['profiles']
    escalation = settings['levels'][settings['contract']['escalation_level']]['profile']
    if not unit.work_unit_id or not unit.parent_task_id or not unit.goal:
        raise CheckpointError("work-unit id, parent task id, and goal are required")
    if unit.task_type not in TASK_FLOORS or unit.interaction_depth < 1:
        raise CheckpointError("unknown task type or invalid interaction depth")
    floor = TASK_FLOORS[unit.task_type]
    reasons = [f"task_type:{unit.task_type}"]
    escalations = (
        (unit.semantic_ambiguity, "semantic_ambiguity", escalation),
        (unit.governance_risk, "governance_risk", escalation),
        (unit.interaction_depth >= 3, "three_or_more_interacting_modules", escalation),
        (unit.evidence_conflict, "contradictory_evidence", escalation),
        (unit.complexity == "architecture", "architecture_complexity", escalation),
    )
    for active, reason, raised in escalations:
        if active:
            reasons.append(reason)
            floor = PROFILES[max(PROFILES.index(floor), PROFILES.index(raised))]
    return floor, reasons


def manual_runtime_authorized(profile: str, task_id: str, work_unit_id: str,
                              authorization: Mapping[str, str] | None) -> bool:
    """Stateless exact-unit command check; host/actor and prior grants confer no permission."""
    return _manual_authorized(profile, task_id, work_unit_id, dict(authorization) if authorization else None)



def verify_reviewed_integration_packet(packet, binding, unit_id, paths, native, root=None):
    """Validate a native L4 decision for mechanical import by the original writer."""
    import hashlib, json, re
    context = {k:binding[k] for k in ('task_id','input_blob','base_commit','executor_thread_id')}
    if (not isinstance(packet,dict) or set(packet) != set(context)|{'target_unit_id','files'}
            or any(packet.get(k) != v for k,v in context.items()) or packet.get('target_unit_id') != unit_id
            or not isinstance(packet.get('files'),dict) or set(packet['files']) != set(paths)
            or native.get('source') != 'NATIVE_TURN_CONTEXT'
            or native.get('thread_id') == binding['executor_thread_id']
            or native.get('parent_thread_id') != binding['executor_thread_id'] or not native.get('turn_id')):
        raise CheckpointError('reviewed integration task/input/base/writer/native scope mismatch')
    settings = routing_settings(root) if root else routing_settings()
    actual = (native.get('model'),native.get('reasoning'))
    matches = [p for p,details in settings['details'].items() if tuple(details) == actual]
    floor = settings['levels']['LEVEL_4']['profile']
    if not any(p in settings['profiles'] and settings['profiles'].index(p)>=settings['profiles'].index(floor) for p in matches):
        raise CheckpointError('reviewed integration requires actual L4 semantic owner')
    for value in packet['files'].values():
        if (not isinstance(value,dict) or set(value) != {'git_blob','sha256'}
                or not re.fullmatch('[a-f0-9]{40}',value['git_blob'])
                or not re.fullmatch('[a-f0-9]{64}',value['sha256'])):
            raise CheckpointError('reviewed integration exact source identities missing')
    canonical = json.dumps(packet,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    return {'packet_sha256':hashlib.sha256(canonical).hexdigest(),
            'review_thread_id':native['thread_id'],'review_turn_id':native['turn_id'],
            'approved_git_blobs':{p:v['git_blob'] for p,v in packet['files'].items()},
            'approved_sha256':{p:v['sha256'] for p,v in packet['files'].items()}}


def _reuse(unit: WorkUnit, handles: Sequence[ReuseHandle], *, new_agent_reason: str | None,
           baton_pointer: str | None) -> tuple[bool, str | None, str | None]:
    for candidate in handles:
        if (candidate.available and candidate.trustworthy and candidate.handle
                and candidate.lineage == unit.lineage and candidate.domain == unit.domain
                and unit.lineage and unit.domain):
            return True, candidate.handle, None
    if new_agent_reason not in NEW_AGENT_REASONS:
        raise CheckpointError("new agent requires a permitted, recorded reason")
    if new_agent_reason in {"prior_unavailable", "prior_failed", "prior_untrustworthy"} and not baton_pointer:
        raise CheckpointError("replacement agent requires a compact baton pointer")
    if not baton_pointer:
        raise CheckpointError("new agent requires an exact compact baton pointer")
    return False, baton_pointer, new_agent_reason


def route_work_unit(
    unit: WorkUnit, *, handles: Sequence[ReuseHandle] = (), adviser: ADVISER | None = None,
    user_runtime_override: str | None = None, new_agent_reason: str | None = None,
    baton_pointer: str | None = None, continuing_owner_handle: str | None = None,
    evidence_hashes: Mapping[str, str] | None = None,
    cache: dict[str, dict[str, Any]] | None = None,
    user_runtime_authorization: Mapping[str, str] | None = None,
    verified_runtime: Mapping[str, str] | None = None,
    available_profiles: Sequence[str] | None = None,
    root=None,
    retry_request=None, retry_accounting=None,
    planner_deterministic_floor=False,
    continuing_owner_profile=None,
) -> dict[str, Any]:
    """Recommend one unit's level; activation and writer authority remain separate."""
    settings = routing_settings(root) if root else routing_settings()
    retry_decision = None
    if retry_request is not None:
        try:
            from tools.retry_guard import retry_disposition
        except ModuleNotFoundError:
            from retry_guard import retry_disposition
        retry_decision = retry_disposition(retry_accounting, retry_request)
    PROFILES = settings['profiles']; NON_AUTOMATIC = settings['manual']; PROFILE_DETAILS = settings['details']
    levels = settings['levels']; level_for = {row['profile']: level for level, row in levels.items()}
    floor, floor_reasons = minimum_floor(unit, root)
    if user_runtime_override is not None and user_runtime_override not in PROFILES + NON_AUTOMATIC:
        raise CheckpointError("unknown user runtime override profile")
    # Planner capability facts enforce activation; legacy standalone callers
    # retain their advisory host-fallback contract without certifying its floor.
    enforce_floor = planner_deterministic_floor or continuing_owner_profile is not None
    manual_authorized = manual_runtime_authorized(
        user_runtime_override, unit.parent_task_id, unit.work_unit_id, user_runtime_authorization)
    if user_runtime_override in NON_AUTOMATIC and not manual_authorized:
        raise CheckpointError("nonautomatic runtime requires exact work-unit user command bound to parent task")
    if user_runtime_authorization and user_runtime_override not in NON_AUTOMATIC:
        raise CheckpointError("nonautomatic authorization does not match a nonautomatic override")
    if continuing_owner_handle:
        if handles or new_agent_reason or baton_pointer:
            raise CheckpointError("continuing owner is exclusive of reuse/new-agent inputs")
        reused, pointer, reason = False, continuing_owner_handle, None
    else:
        reused, pointer, reason = _reuse(unit, handles, new_agent_reason=new_agent_reason,
                                         baton_pointer=baton_pointer)
    choices = {level_for[profile]: levels[level_for[profile]]["display"]
               for profile in PROFILES[PROFILES.index(floor):]}
    choices.update({f"RECOMMEND_{profile}": f"Recommend {profile}; keep automatic floor pending exact user command."
                    for profile in NON_AUTOMATIC})
    # Jev's typed-choice adapter requires at least two named options before it
    # appends its own evidence option. Architecture has only one legal profile.
    choices["NEED_MORE_EVIDENCE"] = "Keep the deterministic floor and request corroboration."
    scope = {
        "question": "Which lawful runtime profile is appropriate for this work unit?",
        "choices": choices,
        "work_unit_id": unit.work_unit_id,
        "goal": unit.goal,
        "task_type": unit.task_type,
        "dependencies": list(unit.dependencies),
        "escalation_triggers": list(unit.escalation_triggers),
    }
    checkpoint = evaluate_checkpoint(
        checkpoint="NEXT_RUNTIME_RECOMMENDATION", input_scope=scope,
        evidence_hashes=evidence_hashes or {},
        deterministic_facts={"minimum_model_floor": floor, "floor_reasons": floor_reasons,
                             "user_runtime_override": user_runtime_override},
        adviser=adviser, cache=cache,
        skip_reason="deterministic_unique_answer" if planner_deterministic_floor else None,
    )
    advice = checkpoint.get("result", {})
    choice = advice.get("choice") if isinstance(advice, Mapping) else None
    if choice in levels:
        choice = levels[choice]["profile"]
    manual_recommendation = None
    recommendation_reason = None
    if isinstance(choice, str) and choice.removeprefix("RECOMMEND_") in NON_AUTOMATIC:
        manual_recommendation = choice.removeprefix("RECOMMEND_")
        recommendation_reason = str(advice.get("rationale") or advice.get("reason") or "Jev advisory escalation")
        choice = None
        checkpoint["override_or_fallback"] = "MANUAL_RECOMMENDATION_ONLY_DETERMINISTIC_FLOOR"
    elif unit.evidence_conflict or unit.complexity == "architecture" or unit.interaction_depth >= 3:
        manual_recommendation = NON_AUTOMATIC[0]
        recommendation_reason = "; ".join(floor_reasons)
    if choice == "NEED_MORE_EVIDENCE":
        choice = None
        checkpoint["override_or_fallback"] = "NEED_MORE_EVIDENCE_DETERMINISTIC_FLOOR"
    elif choice not in PROFILES or choice not in PROFILES[PROFILES.index(floor):]:
        choice = None
        if checkpoint["state"] in {"INVOKED", "REUSED"} and manual_recommendation is None:
            checkpoint["override_or_fallback"] = "INVALID_ROUTING_CHOICE_DETERMINISTIC_FALLBACK"
    recommended = choice or floor
    effective = user_runtime_override or recommended
    override = "USER_RUNTIME_OVERRIDE" if user_runtime_override else (
        "JEV_ADVISORY_WITH_FLOOR" if choice else "DETERMINISTIC_FLOOR_FALLBACK")
    if user_runtime_override:
        checkpoint["override_or_fallback"] = "USER_RUNTIME_OVERRIDE"
    if continuing_owner_profile is not None:
        if (not continuing_owner_handle or continuing_owner_profile not in PROFILES
                or PROFILES.index(continuing_owner_profile) < PROFILES.index(floor)):
            raise CheckpointError('continuing writer does not meet the capability floor')
        if user_runtime_override is not None: raise CheckpointError('continuing writer profile conflicts with runtime override')
        effective = continuing_owner_profile
        override = 'CONTINUING_WRITER_CONFIGURED_PROFILE'
    if available_profiles is not None:
        if any(profile not in PROFILES + NON_AUTOMATIC for profile in available_profiles):
            raise CheckpointError("unknown available runtime profile")
        if effective in NON_AUTOMATIC and effective not in available_profiles:
            manual_recommendation = effective
            recommendation_reason = "Authorized manual runtime unavailable; continue lawful automatic work"
            effective = recommended
            override = "MANUAL_RUNTIME_UNAVAILABLE_AUTOMATIC_FALLBACK"
            checkpoint["override_or_fallback"] = override
    unavailable_probe = bool(verified_runtime and verified_runtime.get("source") == "HOST_RUNTIME_PROBE"
                             and verified_runtime.get("available") is False)
    if unavailable_probe and user_runtime_override in NON_AUTOMATIC:
        manual_recommendation = user_runtime_override
        recommendation_reason = "Host verified manual runtime unavailable; continue lawful automatic work"
        effective = recommended
        override = "MANUAL_RUNTIME_UNAVAILABLE_AUTOMATIC_FALLBACK"
        checkpoint["override_or_fallback"] = override
        # The negative probe proves unavailability, not activation of the fallback.
        verified_runtime = None
    if available_profiles is not None and effective in PROFILES and effective not in available_profiles:
        lawful_profiles = PROFILES[PROFILES.index(floor):] if enforce_floor else PROFILES
        candidates = [p for p in lawful_profiles if p in available_profiles]
        if not candidates:
            raise CheckpointError("no available automatic runtime meets the capability floor")
        effective = max(candidates, key=PROFILES.index)
        override = "AUTOMATIC_CAPABILITY_FALLBACK_RECOMMENDATION_ONLY"
        checkpoint["override_or_fallback"] = override
    model, reasoning = PROFILE_DETAILS.get(effective, (None, None))
    actual = {"model": None, "reasoning": None, "verified": False}
    if verified_runtime:
        if enforce_floor and effective in PROFILES and PROFILES.index(effective) < PROFILES.index(floor):
            raise CheckpointError('native runtime cannot certify activation below the semantic capability floor')
        if verified_runtime.get("source") != "HOST_RUNTIME_PROBE" or verified_runtime.get("available") is not True:
            raise CheckpointError("effective runtime requires a successful host capability probe")
        if effective == "PRO":
            if verified_runtime.get("mode") != "pro" or not verified_runtime.get("model"):
                raise CheckpointError("Pro mode requires a verified host capability")
            model, reasoning = verified_runtime["model"], verified_runtime.get("reasoning")
        if verified_runtime.get("model") != model or verified_runtime.get("reasoning") != reasoning:
            raise CheckpointError("effective runtime does not match verified capability")
        for sealed in (row for row in levels.values() if row.get('sealed')):
            if (model, reasoning) == (sealed['model'], sealed['reasoning']) and not _manual_authorized(
                    sealed['profile'], unit.parent_task_id, unit.work_unit_id,
                    dict(user_runtime_authorization) if user_runtime_authorization else None,
                    **({'root':root} if root is not None else {})):
                raise CheckpointError('sealed runtime identity requires exact canonical task/unit unseal approval')
        actual = {"model": model, "reasoning": reasoning, "verified": True, "source": "HOST_RUNTIME_PROBE"}
    return {
        "work_unit_id": unit.work_unit_id, "parent_task_id": unit.parent_task_id,
        "goal": unit.goal, "task_type": unit.task_type, "complexity": unit.complexity,
        "semantic_ambiguity": unit.semantic_ambiguity, "interaction_depth": unit.interaction_depth,
        "governance_risk": unit.governance_risk, "evidence_conflict": unit.evidence_conflict,
        "dependencies": list(unit.dependencies), "recommended_model_class": PROFILE_DETAILS[recommended][0],
        "recommended_reasoning": PROFILE_DETAILS[recommended][1], "minimum_model_floor": floor,
        "downgrade_allowed": effective != recommended,
        "semantic_floor_satisfied": effective not in PROFILES or PROFILES.index(effective) >= PROFILES.index(floor),
        "escalation_triggers": list(unit.escalation_triggers) + floor_reasons,
        "jev_confidence_or_uncertainty": checkpoint["confidence_or_uncertainty"],
        "deterministic_override": override, "effective_model_and_reasoning": actual,
        "recommended_level": level_for[recommended],
        "recommendation_is_permission_gate": False,
        "recommended_runtime_display": levels[level_for[recommended]]["display"],
        "resolved_recommended_runtime": dict(levels[level_for[recommended]]),
        "effective_level": level_for.get(effective),
        "actual_runtime_receipt": {"runtime": dict(actual), "handle": pointer, "reused": reused},
        "retry_disposition": retry_decision,
        "requested_profile": effective,
        "effective_profile": effective,
        "manual_escalation_recommended": manual_recommendation,
        "manual_escalation_reason": recommendation_reason,
        "manual_authorization_present": manual_authorized,
        "manual_authorization_scope": dict(user_runtime_authorization) if manual_authorized else None,
        "manual_runtime_unavailable_verified": unavailable_probe and manual_authorized,
        "routing_reason": "; ".join(floor_reasons + [override] + (["CONTINUING_OWNER"] if continuing_owner_handle else [])),
        "reused_agent_or_thread": reused, "reuse_handle_or_baton_pointer": pointer,
        "new_agent_reason_if_any": reason, "continuing_owner": bool(continuing_owner_handle),
        "parallel_with": list(unit.parallel_with),
        "scope_paths": list(unit.scope_paths), "jev_checkpoint": checkpoint,
        "read_paths": list(unit.read_paths), "shared_state": list(unit.shared_state),
        "lineage": unit.lineage, "domain": unit.domain,
    }


def audit_runtime_execution(decisions, records, root=None):
    """Audit recommendation versus actual invocation, including justified cost."""
    settings = routing_settings(root) if root else routing_settings()
    result = []
    for decision in decisions:
        record = records.get(decision['work_unit_id'], {})
        actual = record.get('native_runtime', {})
        profile = record.get('runtime_profile')
        if profile not in settings['profiles'] or not isinstance(actual, Mapping):
            raise CheckpointError('actual work-unit runtime is missing')
        if (actual.get('model'), actual.get('reasoning')) != settings['details'][profile]:
            raise CheckpointError('actual work-unit model/effort mismatch')
        recommended = decision['minimum_model_floor']
        escalation = record.get('escalation_reason')
        if settings['profiles'].index(profile) < settings['profiles'].index(recommended):
            raise CheckpointError('actual work-unit below deterministic floor')
        if profile != recommended and not escalation and decision.get('deterministic_override') != 'USER_RUNTIME_OVERRIDE':
            raise CheckpointError('higher work-unit runtime needs an escalation reason')
        result.append({'unit_id':decision['work_unit_id'], 'recommended_profile':recommended,
                       'actual_profile':profile, 'model':actual['model'], 'effort':actual['reasoning'],
                       'escalation_reason':escalation, 'runtime_seconds':record.get('runtime_seconds'),
                       'tokens':record.get('tokens')})
    if result and all(r['actual_profile'] == 'SOL_XHIGH' for r in result) and any(
            r['recommended_profile'] != 'SOL_XHIGH' and not r['escalation_reason'] for r in result) and not all(
            d.get('deterministic_override') == 'USER_RUNTIME_OVERRIDE' for d in decisions):
        raise CheckpointError('unjustified 100%-XHigh execution')
    return {'status':'PASS','units':result,'unavailable_cost_metadata':'null means unavailable, never zero'}


def routing_manifest(task_id: str, decisions: Sequence[Mapping[str, Any]], *,
                     repeated_context_bytes: int | None = None,
                     compact_baton_bytes: int | None = None,
                     completed_units: Sequence[str] = ()) -> dict[str, Any]:
    """Audit routing decisions and genuine parallel independence (no shared scope/dependency)."""
    if any(value is not None and (not isinstance(value, int) or value < 0)
           for value in (repeated_context_bytes, compact_baton_bytes)):
        raise CheckpointError("context sizes cannot be negative")
    by_id = {d["work_unit_id"]: d for d in decisions}
    if len(by_id) != len(decisions) or any(d["parent_task_id"] != task_id for d in decisions):
        raise CheckpointError("routing decisions must have unique IDs and matching parent task")
    replacements={}
    for d in decisions:
        if d['work_unit_id'] not in completed_units and d.get('new_agent_reason_if_any') and d.get('lineage') and d.get('domain'):
            replacements.setdefault((d['lineage'],d['domain']),set()).add(d['reuse_handle_or_baton_pointer'])
    if any(len(actors)>1 for actors in replacements.values()):
        raise CheckpointError('same lineage/domain cannot fan out replacements by stage or substep')
    pending = {n:set(d.get('dependencies',())) for n,d in by_id.items()}
    if any(deps-set(by_id) for deps in pending.values()):
        raise CheckpointError('routing dependency is undeclared')
    ancestors = {}
    def visit(n, trail=()):
        if n in trail: raise CheckpointError('routing dependency cycle')
        if n not in ancestors:
            ancestors[n] = set(pending[n])
            for dep in pending[n]: ancestors[n].update(visit(dep,trail+(n,)))
        return ancestors[n]
    for n in by_id: visit(n)
    def actor(decision):
        if decision.get('new_agent_reason_if_any') and not decision.get('reused_agent_or_thread'):
            return decision.get('activated_thread_id') or decision.get('reuse_handle_or_baton_pointer')
        return decision.get('reuse_handle_or_baton_pointer')
    def overlap(first,second):
        for a in first:
            for b in second:
                a=a.replace('\\','/').casefold();b=b.replace('\\','/').casefold()
                if (fnmatch.fnmatchcase(a,b) or fnmatch.fnmatchcase(b,a)
                        or ('*' in a and '*' in b and
                            (a.split('*',1)[0].startswith(b.split('*',1)[0])
                             or b.split('*',1)[0].startswith(a.split('*',1)[0])))):
                    return True
        return False
    def independent(a,b):
        x,y=by_id[a],by_id[b]
        return not (a in ancestors[b] or b in ancestors[a]
            or actor(x) == actor(y)
            or set(x.get('shared_state',())) & set(y.get('shared_state',()))
            or overlap(x.get('scope_paths',()),y.get('scope_paths',()))
            or overlap(x.get('scope_paths',()),y.get('read_paths',()))
            or overlap(y.get('scope_paths',()),x.get('read_paths',())))
    parallel = []
    for decision in decisions:
        for peer_id in decision.get("parallel_with", []):
            if peer_id not in by_id or peer_id == decision["work_unit_id"]:
                raise CheckpointError("parallel peer must name a distinct routed work unit")
            if not independent(decision['work_unit_id'],peer_id):
                raise CheckpointError("parallel units share scope, actor, state or dependency")
            parallel.append(sorted((decision["work_unit_id"], peer_id)))
    waves=[]
    while pending:
        ready=sorted(n for n,deps in pending.items() if not deps)
        if not ready: raise CheckpointError('routing dependency cycle')
        wave=[]
        for n in ready:
            if all(independent(n,other) for other in wave): wave.append(n)
        waves.append(wave)
        for n in wave: del pending[n]
        for deps in pending.values(): deps.difference_update(wave)
    return {"schema_version": 1, "parent_task_id": task_id, "work_units": list(decisions),
            "execution_waves": waves,
            "stats": {"reused_handle_count": sum(bool(d["reused_agent_or_thread"]) for d in decisions),
                      "continuing_owner_count": sum(bool(d.get("continuing_owner")) for d in decisions),
                      "new_agent_count": sum(bool(d["new_agent_reason_if_any"]) for d in decisions),
                      "distinct_reused_handles": len({d['reuse_handle_or_baton_pointer'] for d in decisions if d['reused_agent_or_thread']}),
                      "planned_new_actor_count": len({actor(d) for d in decisions if d['new_agent_reason_if_any']}),
                      "compact_baton_bytes": compact_baton_bytes,
                      "repeated_context_bytes": repeated_context_bytes,
                      "independent_parallel_pairs": [list(pair) for pair in sorted({tuple(p) for p in parallel})]}}
