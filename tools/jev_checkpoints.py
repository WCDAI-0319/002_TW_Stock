"""Typed Jev checkpoint orchestration, deterministic fallback, and evidence audit."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Callable, Mapping


ADVISER = Callable[[dict[str, Any]], Mapping[str, Any]]

CHECKPOINTS: dict[str, dict[str, str]] = {
    'NEXT_TASK_REVIEW': {'decision_class':'lawful_next_action_ranking','risk_level':'LOW'},
    "TASK_START_CONTEXT": {"decision_class": "context_relevance", "risk_level": "LOW"},
    "MULTI_PATH_NEXT_ACTION": {"decision_class": "lawful_next_action_ranking", "risk_level": "LOW"},
    "BLOCKED_PRECHECK": {"decision_class": "blocker_root_cause_triage", "risk_level": "MEDIUM"},
    "CANDIDATE_TRIAGE": {"decision_class": "candidate_maturity_duplicate_dominance_tradeoff", "risk_level": "MEDIUM"},
    "MODEL_READINESS": {"decision_class": "model_maturity_and_readiness", "risk_level": "MEDIUM"},
    "DATA_READINESS": {"decision_class": "data_governance_and_completeness_risk", "risk_level": "MEDIUM"},
    "INTERACTION_REVIEW": {"decision_class": "interaction_coverage_review", "risk_level": "MEDIUM"},
    "CLEANUP_QUARANTINE_TRIAGE": {"decision_class": "cleanup_disposition", "risk_level": "HIGH"},
    "TERMINAL_UNRESOLVED_RISK": {"decision_class": "terminal_maturity_and_unresolved_risk", "risk_level": "MEDIUM"},
    "NEXT_RUNTIME_RECOMMENDATION": {"decision_class": "runtime_model_recommendation", "risk_level": "LOW"},
}

MODEL_READINESS_FIELDS = (
    "maturity",
    "alpha_effect_evidence_strength",
    "cross_year_regime_robustness",
    "strongest_year_dependence",
    "interaction_coverage_and_unresolved_interactions",
    "parameter_neighborhood_stability",
    "concentration_utilization_and_structural_side_effects",
    "downside_and_mdd_behavior",
    "turnover_cost_and_execution_sensitivity",
    "benchmark_dependence",
    "hindsight_and_leakage_risk",
    "candidate_uniqueness_vs_alternatives",
    "reproducibility_and_lineage_state",
    "unresolved_material_paths",
)

DATA_READINESS_FIELDS = (
    "definition_complete",
    "reference_complete",
    "bytes_present",
    "rebuildable",
    "replay_verified",
    "pit_certified",
    "restore_tested",
    "source_provenance_integrity",
    "decision_time_availability",
    "legacy_engine_or_semantic_incompatibility",
    "missing_source_bytes_or_coverage",
    "gap_impact_classification",
)

NEXT_RUNTIME_FIELDS = (
    "next_task_type",
    "gpt_coordinator_model_class",
    "gpt_reasoning_level",
    "codex_execution_profile",
    "rationale",
    "context_scope",
    "cold_paths_to_avoid",
    "expected_workload",
    "escalation_condition",
    "jev_start_and_decision_classes",
    "supporting_evidence_hashes",
    "advisory_only",
)

_SKIP_REASONS = {
    "deterministic_unique_answer",
    "no_meaningful_decision",
    "cached_result_reused",
    "data_minimization_forbids_input",
    "jev_unavailable",
    "malformed_output",
    "irrelevant_to_task",
}
_MATURITIES = {
    "EXPLORATORY",
    "RESEARCH_CANDIDATE",
    "GENERAL_SOLUTION_CANDIDATE",
    "INTEGRATION_READY",
    "PROMOTION_BLOCKED",
}


class CheckpointError(ValueError):
    """Raised when checkpoint inputs or terminal evidence violate the contract."""


def resolve_delegated_choice(
    record: Mapping[str, Any], *, level: str, allowed_choices: set[str],
    preauthorized: bool, deterministic_guards_passed: bool, backup_verified: bool = False,
) -> str | None:
    """Return a bounded Jev selection only after independent guards pass."""
    if level not in {"DECIDE", "DECIDE_WITH_GUARDS", "ADVISE_ONLY"}:
        raise CheckpointError("unknown Jev delegation level")
    if level == "ADVISE_ONLY" or not preauthorized or not deterministic_guards_passed:
        return None
    if level == "DECIDE_WITH_GUARDS" and not backup_verified:
        return None
    if record.get("state") not in {"INVOKED", "REUSED"} or record.get("override_or_fallback") == "DETERMINISTIC_WINS":
        return None
    result = record.get("result")
    choice = result.get("choice") if isinstance(result, Mapping) else None
    return choice if isinstance(choice, str) and choice in allowed_choices else None


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def fingerprint_input(
    checkpoint: str, input_scope: Any, evidence_hashes: Mapping[str, str],
    deterministic_facts: Mapping[str, Any] | None = None,
) -> str:
    if checkpoint not in CHECKPOINTS:
        raise CheckpointError(f"unknown checkpoint: {checkpoint}")
    for path, digest in evidence_hashes.items():
        if not isinstance(path, str) or not isinstance(digest, str) or len(digest) != 64:
            raise CheckpointError("evidence fingerprints must be path-to-SHA256 mappings")
        try:
            int(digest, 16)
        except ValueError as error:
            raise CheckpointError("evidence fingerprints must be path-to-SHA256 mappings") from error
    payload = {
        "checkpoint": checkpoint,
        "decision_class": CHECKPOINTS[checkpoint]["decision_class"],
        "input_scope": input_scope,
        "evidence_hashes": dict(evidence_hashes),
        "deterministic_facts": dict(deterministic_facts or {}),
    }
    return hashlib.sha256(_canonical(payload)).hexdigest()


def _guard_typed_choices(result, input_scope, checkpoint):
    """Validate supplied typed ranks; a choice cannot create another alternative."""
    if not isinstance(input_scope, Mapping) or not isinstance(input_scope.get('choices'), Mapping): return
    choices = set(input_scope['choices']) | {'NEED_MORE_EVIDENCE'}
    if checkpoint == 'NEXT_RUNTIME_RECOMMENDATION' and isinstance(result, dict) and result.get('choice') not in choices:
        # Preserve the old adviser API's profile spelling through the sole LEVEL owner.
        from tools.runtime_levels import routing_settings
        settings = routing_settings()
        aliases = {v['profile']: k for k, v in settings['levels'].items()}
        aliases.update({profile: 'RECOMMEND_' + profile for profile in settings['manual']})
        alias = aliases.get(result.get('choice'))
        if alias in choices: result['choice'] = alias
    if not isinstance(result, Mapping) or result.get('choice') not in choices:
        raise ValueError('illegal typed advisory choice')
    probabilities = result.get('probabilities')
    if probabilities is not None:
        if (not isinstance(probabilities, Mapping) or set(probabilities) - choices
                or not set(input_scope['choices']).issubset(probabilities)
                or any(isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p)
                       or not 0 <= p <= 1 for p in probabilities.values())
                or not math.isclose(sum(probabilities.values()), 1.0, abs_tol=.02)
                or probabilities.get(result['choice'], -1) < max(probabilities.values()) - 1e-8):
            raise ValueError('invalid typed advisory probabilities')
        ranked = result.get('ranked_choices')
        if ranked is not None and ranked != sorted(probabilities, key=probabilities.get, reverse=True):
            raise ValueError('invalid typed advisory ranking')


def evaluate_checkpoint(
    *,
    checkpoint: str,
    input_scope: Any,
    evidence_hashes: Mapping[str, str],
    deterministic_facts: Mapping[str, Any],
    adviser: ADVISER | None = None,
    cache: dict[str, dict[str, Any]] | None = None,
    skip_reason: str | None = None,
    deterministic_conflict: bool = False,
) -> dict[str, Any]:
    """Bounded advisory library seam, including Planner legal-plan optimization.

    Invoke once, reuse exact-fingerprint cache, or record a deterministic skip.
    The caller verifies every chosen alternative; this seam grants no legality.
    """
    if checkpoint not in CHECKPOINTS:
        raise CheckpointError(f"unknown checkpoint: {checkpoint}")
    if skip_reason and skip_reason not in _SKIP_REASONS:
        raise CheckpointError(f"invalid skip reason: {skip_reason}")
    spec = CHECKPOINTS[checkpoint]
    fingerprint = fingerprint_input(checkpoint, input_scope, evidence_hashes, deterministic_facts)
    record: dict[str, Any] = {
        "checkpoint": checkpoint,
        "decision_class": spec["decision_class"],
        "risk_level": spec["risk_level"],
        "jev_invoked": False,
        "input_scope": input_scope,
        "input_evidence_hashes_or_compact_fingerprint": {"sha256": fingerprint},
        "input_fingerprint": fingerprint,
        "result": None,
        "confidence_or_uncertainty": None,
        "deterministic_facts": dict(deterministic_facts),
        "advisory_effect": "NONE",
        "override_or_fallback": "DETERMINISTIC_FALLBACK",
        "material_effect": False,
        "skip_reason": None,
    }
    if skip_reason:
        if skip_reason == "cached_result_reused":
            raise CheckpointError("cache reuse must be resolved from the cache, not declared as a skip")
        record.update({"state": "SKIPPED", "skip_reason": skip_reason})
        return record

    key = f"{spec['decision_class']}:{fingerprint}"
    if cache is not None and key in cache:
        record.update(copy.deepcopy(cache[key]))
        record["state"] = "REUSED"
        record["jev_invoked"] = False
        record["skip_reason"] = "cached_result_reused"
        record["override_or_fallback"] = "CACHED_ADVISORY_REUSED"
        return record

    if adviser is None:
        try:
            from tools.jev_adapter import resolve_adviser
        except ModuleNotFoundError:
            from jev_adapter import resolve_adviser
        adviser = resolve_adviser()
    if adviser is None:
        record.update({"state": "SKIPPED", "skip_reason": "jev_unavailable"})
        record['failure_class'] = 'CREDENTIALS_UNAVAILABLE'
        if cache is not None: cache[key] = copy.deepcopy(record)
        return record

    payload = {
        "checkpoint": checkpoint,
        "decision_class": spec["decision_class"],
        "risk_level": spec["risk_level"],
        "input_scope": input_scope,
        "input_fingerprint": fingerprint,
        "deterministic_facts": dict(deterministic_facts),
    }
    try:
        response = adviser(payload)
        if not isinstance(response, Mapping) or not response.get("result"):
            raise ValueError("advisory result is missing")
        _guard_typed_choices(response['result'], input_scope, checkpoint)
        confidence = response.get("confidence", response.get("uncertainty"))
        if confidence is not None:
            if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not math.isfinite(confidence):
                raise ValueError("confidence/uncertainty must be a finite number when present")
            if not 0 <= float(confidence) <= 1:
                raise ValueError("confidence/uncertainty must be between zero and one")
    except Exception as error:
        if type(error).__name__ == 'JevUnavailable':
            record.update({'state':'SKIPPED','skip_reason':'jev_unavailable',
                           'failure_class':str(error) if str(error) in {'CREDENTIALS_UNAVAILABLE','SERVICE_UNAVAILABLE','HTTP_401','HTTP_403','HTTP_429','HTTP_500','HTTP_502','HTTP_503','HTTP_504'} else 'SERVICE_FAILURE'})
            if cache is not None: cache[key] = copy.deepcopy(record)
            return record
        record.update({"state": "SKIPPED", "skip_reason": "malformed_output"})
        if cache is not None: cache[key] = copy.deepcopy(record)
        return record

    forbidden_fields = sorted(str(name) for name in response if str(name).startswith("authorizes_") or str(name) in {"authorize", "authority_override"})
    record.update(
        {
            "state": "INVOKED",
            "jev_invoked": True,
            "result": response["result"],
            "confidence_or_uncertainty": confidence,
            "advisory_effect": (
                "FLAG_OR_TRIAGE_ONLY"
                if spec["risk_level"] == "HIGH"
                else "ADVISORY_RETAINED_NONAUTHORITATIVE"
                if deterministic_conflict or forbidden_fields
                else {
                    "LOW": "ADVISORY_MAY_INFORM_ROUTING",
                    "MEDIUM": "ADVISORY_MAY_RANK_LAWFUL_PATHS_SUBJECT_TO_EVIDENCE",
                }[spec["risk_level"]]
            ),
            "override_or_fallback": (
                "DETERMINISTIC_WINS" if deterministic_conflict or forbidden_fields else "ADVISORY_RETAINED_NONAUTHORITATIVE"
            ),
            "material_effect": bool(response.get("material_effect", False)) and not (deterministic_conflict or forbidden_fields),
        }
    )
    if forbidden_fields:
        record["deterministic_facts"] = {**dict(deterministic_facts), "rejected_advisory_fields": forbidden_fields}
    if isinstance(response.get('service_metadata'), Mapping):
        public_fields = {'model', 'latency_ms', 'status', 'secrets_sent_in_payload', 'authentication'}
        record['service_metadata'] = {k:v for k,v in response['service_metadata'].items() if k in public_fields}
    if cache is not None:
        cached_record = copy.deepcopy(record)
        cached_record.pop("state", None)
        cached_record["jev_invoked"] = True
        cache[key] = cached_record
    return record


def review_next_actions(*, actions: list[dict[str, Any]], evidence_hashes: Mapping[str,str],
                        adviser: ADVISER | None = None, cache=None) -> dict[str, Any]:
    """Review already-filtered lawful paths, including a single path, without closing by opinion."""
    if not actions or len(actions)>62 or len({a['task_id'] for a in actions})!=len(actions):
        raise CheckpointError('next review requires 1..62 distinct deterministic lawful actions')
    choices = {}
    selections = {}
    for index, action in enumerate(actions):
        for disposition in ('DO_NOW','DEFER','NO_ACTIONABLE_VALUE','CLOSED_BY_EVIDENCE'):
            if disposition=='CLOSED_BY_EVIDENCE' and action.get('closure_evidence_verified') is not True:
                continue
            key=f'A{index}_{disposition}'
            selections[key]=(action['task_id'],disposition)
            choices[key]=f"{disposition}: {action['goal']}"
    record=evaluate_checkpoint(
        checkpoint='NEXT_TASK_REVIEW',
        input_scope={'question':'Rank a lawful next action; deferral is not exhaustion.',
                     'choices':choices,'actions':[{'task_id':a['task_id'],'goal':a['goal'],
                                                  'fingerprint':a['fingerprint']} for a in actions]},
        evidence_hashes=evidence_hashes,
        deterministic_facts={'lawful_actions_prechecked':True,
                             'closure_evidence_verified':all(a.get('closure_evidence_verified') is True for a in actions)},
        adviser=adviser,cache=cache)
    record['dispositions']={}
    if record['state'] in {'INVOKED','REUSED'}:
        answer=record['result']
        choice=answer.get('choice') if isinstance(answer,Mapping) else None
        if choice in selections:
            record['dispositions']={a['task_id']:'DEFER' for a in actions}
            task_id, disposition=selections[choice]
            record['dispositions'][task_id]=disposition
        elif choice=='NEED_MORE_EVIDENCE':
            record['dispositions']={a['task_id']:'DEFER' for a in actions}
        else:
            record.update(state='SKIPPED',skip_reason='malformed_output',jev_invoked=False,
                          result=None,advisory_effect='NONE',override_or_fallback='DETERMINISTIC_FALLBACK',material_effect=False)
    return record


def load_jev_policy(path: Path) -> dict[str, Any]:
    policy = json.loads(path.read_text(encoding="utf-8"))
    jev = policy.get("jev_advisory", {})
    confidence = jev.get("confidence", {})
    if confidence.get("semantics") != "metadata_only" or confidence.get("universal_threshold") is not None:
        raise CheckpointError("confidence must be metadata-only without a universal threshold")
    configured = jev.get("checkpoints", {})
    if set(configured) != set(CHECKPOINTS):
        raise CheckpointError("policy checkpoint coverage does not match lifecycle contract")
    for name, spec in CHECKPOINTS.items():
        if configured[name].get("decision_class") != spec["decision_class"] or configured[name].get("risk_level") != spec["risk_level"]:
            raise CheckpointError(f"policy checkpoint contract mismatch: {name}")
    return jev


def audit_manifest(manifest: Mapping[str, Any], *, resolved_plan=None, root=None) -> None:
    if manifest.get('schema_version') == 3:
        # Prospective focused review replaces a checklist of unrelated SKIPPED
        # calls. Legacy schemas keep their exact historical coverage contract.
        review = manifest.get('terminal_path_review', {})
        if review.get('kind') == 'USER_PAUSE_BLOCKED':
            if root is None: raise CheckpointError('user pause requires exact Git authority verification')
            try:
                from tools.execution_planner import verify_user_pause_blocked
            except ModuleNotFoundError:
                from execution_planner import verify_user_pause_blocked
            try:
                verify_user_pause_blocked(root, manifest, plan=resolved_plan)
            except (ValueError, OSError) as error:
                raise CheckpointError(str(error)) from error
            if (review.get('task_id') != manifest['task_id']
                    or review.get('input_blob') != manifest['authorized_input_blob']
                    or review.get('base_commit') != manifest['base_commit']
                    or review.get('result') != 'PASS' or review.get('unresolved_findings') != 0
                    or review.get('source_bindings') != manifest['user_pause_blocked']['source_effect_inventory']):
                raise CheckpointError('user pause deterministic terminal record mismatch')
            return
        if (not manifest.get('task_id') or review.get('task_id') != manifest['task_id']
                or review.get('input_blob') != manifest.get('authorized_input_blob')
                or review.get('base_commit') != manifest.get('base_commit')
                or review.get('result') != 'PASS' or review.get('unresolved_findings') != 0
                or not isinstance(review.get('source_bindings'), dict) or not review['source_bindings']):
            raise CheckpointError('focused terminal review binding/result missing')
        if review.get('kind') == 'INDEPENDENT_TERMINAL_OVERLAY':
            if root is None or resolved_plan is None:
                raise CheckpointError('terminal overlay needs canonical resolved plan and authority')
            try:
                from tools.execution_planner import verify_terminal_review_overlay_authority, PlanError
            except ModuleNotFoundError:
                from execution_planner import verify_terminal_review_overlay_authority, PlanError
            proof=manifest.get('terminal_review_overlay_proof',{})
            pointer=json.loads((Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
            owner=pointer.get('current_task',{})
            if not proof or any(owner.get(k) != v for k,v in proof.items()):
                raise CheckpointError('terminal overlay differs from canonical control proof')
            try: authority=verify_terminal_review_overlay_authority(root,resolved_plan,proof)
            except (PlanError,OSError) as error: raise CheckpointError(str(error)) from error
            b=resolved_plan.get('binding',{}); native=review.get('native_runtime',{})
            executor=manifest.get('executor_thread_id')
            if (manifest.get('status') != 'COMPLETE' or manifest.get('frozen_v62',{}).get('accepted_done') != 42
                    or type(manifest.get('scientific_execution_count')) is not int or manifest['scientific_execution_count'] != 4
                    or b.get('task_id') != manifest['task_id'] or b.get('input_blob') != manifest['authorized_input_blob']
                    or b.get('base_commit') != manifest['base_commit'] or b.get('executor_thread_id') != executor
                    or review.get('material_effect') is not False or review.get('read_only') is not True
                    or not executor or native.get('source') != 'NATIVE_TURN_CONTEXT' or not native.get('turn_id')
                    or not native.get('thread_id') or native['thread_id'] == executor
                    or native.get('parent_thread_id') != executor or not native.get('agent_path')
                    or any(r.get('state') != 'DONE' for r in resolved_plan.get('ledger',{}).get('units',{}).values())):
                raise CheckpointError('terminal overlay COMPLETE/read-only/native identity mismatch')
            unit_id='A_R5_HELD_ROBUSTNESS_OUTCOME_REVIEW'
            unit=resolved_plan.get('ledger',{}).get('units',{}).get(unit_id,{})
            outputs=resolved_plan.get('units_by_id',{}).get(unit_id,{}).get('outputs',[])
            if len(outputs) != 1: raise CheckpointError('terminal overlay sealed science review output missing')
            sealed=unit.get('outputs',{}).get(outputs[0],{})
            prior=sealed.get('source_bindings',{})
            additional=set(authority['overlay']['terminal_review_scope']['add_exact_missing_bindings']) | authority['fallback_paths'] | authority.get('compatibility_review_paths',set())
            if (sealed.get('status') != 'PASS' or sealed.get('unresolved_findings') != 0 or not prior
                    or set(review['source_bindings']) != set(prior) | additional
                    or any(review['source_bindings'].get(p) != binding for p,binding in prior.items())):
                raise CheckpointError('terminal overlay missing/extra/rewritten sealed source bindings')
        elif review.get('kind') == 'INDEPENDENT_REVIEW':
            native = review.get('native_runtime', {})
            executor = manifest.get('executor_thread_id')
            if (not executor or native.get('source') != 'NATIVE_TURN_CONTEXT' or not native.get('turn_id')
                    or not native.get('thread_id') or native['thread_id'] == executor
                    or native.get('parent_thread_id') != executor or not native.get('agent_path')):
                raise CheckpointError('focused independent review native provenance missing')
            if manifest.get('current_execution_plan_reference') and resolved_plan is None:
                raise CheckpointError('focused independent review needs canonical resolved plan')
            plan = resolved_plan if resolved_plan is not None else manifest.get('execution_plan',{})
            unit = plan.get('ledger',{}).get('units',{}).get(native.get('unit_id'),{})
            declared = plan.get('units_by_id',{}).get(native.get('unit_id'),{}).get('outputs',[])
            if len(declared)>1:
                raise CheckpointError('focused independent review requires one declared output')
            output_field = declared[0] if len(declared)==1 else 'result'
            result = unit.get('outputs',{}).get(output_field,{})
            if (unit.get('state') != 'DONE' or unit.get('native_runtime') != native or result.get('status') != 'PASS'
                    or result.get('unresolved_findings') != 0 or result.get('source_bindings') != review['source_bindings']):
                raise CheckpointError('focused independent review differs from sealed native unit result')
        elif review.get('kind') == 'JEV_ADVISORY':
            record = review.get('jev_record', {})
            if (record.get('checkpoint') != 'NEXT_TASK_REVIEW' or record.get('state') not in {'INVOKED','REUSED'}
                    or record.get('result') != {'choice':'PASS','unresolved_findings':0}
                    or record.get('material_effect') is not False
                    or record.get('jev_invoked') is not (record.get('state') == 'INVOKED')
                    or record.get('decision_class') != CHECKPOINTS['NEXT_TASK_REVIEW']['decision_class']
                    or record.get('risk_level') != CHECKPOINTS['NEXT_TASK_REVIEW']['risk_level']):
                raise CheckpointError('focused Jev review advisory missing')
            scope = record.get('input_scope',{}); facts = record.get('deterministic_facts',{})
            identity = {'task_id':manifest['task_id'],'input_blob':manifest['authorized_input_blob'],
                        'base_commit':manifest['base_commit'],'source_bindings':review['source_bindings']}
            evidence = {p:b.get('sha256') for p,b in review['source_bindings'].items()}
            if (any(scope.get(k) != v for k,v in identity.items())
                    or record.get('input_fingerprint') != fingerprint_input('NEXT_TASK_REVIEW',scope,evidence,facts)
                    or record.get('input_evidence_hashes_or_compact_fingerprint') != {'sha256':record['input_fingerprint']}):
                raise CheckpointError('focused Jev review advisory task/source fingerprint mismatch')
        else:
            raise CheckpointError('focused terminal review needs independent reviewer or Jev')
        return
    if manifest.get("schema_version") not in {1,2} or not manifest.get("task_id"):
        raise CheckpointError("manifest schema_version and task_id are required")
    records = manifest.get("checkpoints")
    if not isinstance(records, list):
        raise CheckpointError("checkpoints must be a list")
    by_name = {record.get("checkpoint"): record for record in records if isinstance(record, Mapping)}
    expected=set(CHECKPOINTS)
    if manifest.get('schema_version')==1 and 'NEXT_TASK_REVIEW' not in by_name:
        expected.remove('NEXT_TASK_REVIEW')  # Preserved historical manifests are immutable.
    if len(by_name) != len(records) or set(by_name) != expected:
        raise CheckpointError("checkpoint coverage must include each lifecycle checkpoint exactly once")
    required_record_fields = {
        "decision_class", "risk_level", "state", "jev_invoked", "input_scope",
        "input_evidence_hashes_or_compact_fingerprint",
        "input_fingerprint", "result", "confidence_or_uncertainty", "deterministic_facts",
        "advisory_effect", "override_or_fallback", "material_effect",
    }
    for name, record in by_name.items():
        missing = required_record_fields - set(record)
        if missing:
            raise CheckpointError(f"{name} missing record fields: {', '.join(sorted(missing))}")
        if record["decision_class"] != CHECKPOINTS[name]["decision_class"] or record["risk_level"] != CHECKPOINTS[name]["risk_level"]:
            raise CheckpointError(f"{name} decision class or risk level mismatch")
        if record["state"] in {"SKIPPED", "REUSED"}:
            if not record.get("skip_reason"):
                raise CheckpointError(f"{name} skip/reuse requires skip_reason")
            if record["state"] == "SKIPPED" and record["jev_invoked"]:
                raise CheckpointError(f"{name} cannot be skipped and invoked")
        elif record["state"] == "INVOKED":
            if not record["jev_invoked"] or not record.get("result"):
                raise CheckpointError(f"{name} invoked state requires a Jev result")
            if record.get("skip_reason") is not None:
                raise CheckpointError(f"{name} invoked state cannot also be skipped")
            if record["risk_level"] == "HIGH" and record["advisory_effect"] not in {"FLAG_OR_TRIAGE_ONLY", "ADVISORY_RETAINED_NONAUTHORITATIVE"}:
                raise CheckpointError(f"{name} high-risk advice cannot have authority effect")
        else:
            raise CheckpointError(f"{name} has an unknown checkpoint state")
    if manifest.get('schema_version')==2 and manifest.get('plausible_next_step'):
        review=by_name['NEXT_TASK_REVIEW']
        if review['state']=='SKIPPED' and review.get('skip_reason') not in {'jev_unavailable','malformed_output'}:
            raise CheckpointError('mandatory next-task review must invoke or record unavailable/malformed fallback')
        if any(v=='CLOSED_BY_EVIDENCE' for v in review.get('dispositions',{}).values()) and not review['deterministic_facts'].get('closure_evidence_verified'):
            raise CheckpointError('Jev closure requires deterministic corroboration')

    model = manifest.get("model_readiness")
    if not isinstance(model, Mapping):
        raise CheckpointError("model_readiness record is required")
    missing_model = set(MODEL_READINESS_FIELDS) - set(model)
    if missing_model:
        raise CheckpointError("model_readiness missing fields: " + ", ".join(sorted(missing_model)))
    if model.get("maturity") not in _MATURITIES | {"UNKNOWN"}:
        raise CheckpointError("model_readiness maturity is invalid")

    data = manifest.get("data_readiness")
    if not isinstance(data, Mapping):
        raise CheckpointError("data_readiness record is required")
    missing_data = set(DATA_READINESS_FIELDS) - set(data)
    if missing_data:
        raise CheckpointError("data_readiness missing fields: " + ", ".join(sorted(missing_data)))
    impacts = data.get("gap_impact_classification")
    if not isinstance(impacts, Mapping):
        raise CheckpointError("data_readiness gap_impact_classification must map each gap independently")
    valid_impacts = {"HARMLESS_FOR_CURRENT_RESEARCH", "MATERIAL_TO_INTERPRETATION", "BLOCKING_PROMOTION", "UNKNOWN"}
    if any(value not in valid_impacts for value in impacts.values()):
        raise CheckpointError("data_readiness contains an invalid gap impact classification")

    if manifest.get("plausible_next_step"):
        recommendation = manifest.get("next_runtime_recommendation")
        if not isinstance(recommendation, Mapping):
            raise CheckpointError("next_runtime_recommendation is required when a next step is plausible")
        missing_runtime = set(NEXT_RUNTIME_FIELDS) - set(recommendation)
        if missing_runtime:
            raise CheckpointError("next_runtime_recommendation missing fields: " + ", ".join(sorted(missing_runtime)))
        if recommendation.get("advisory_only") is not True:
            raise CheckpointError("next_runtime_recommendation must remain advisory")


def resolve_terminal_audit_plan(root, manifest):
    """Resolve the existing exact owner; never compile or rewrite an inline plan."""
    if manifest.get('schema_version')==3 and (manifest.get('current_execution_plan_reference') or
            manifest.get('terminal_path_review',{}).get('kind')=='INDEPENDENT_TERMINAL_OVERLAY'):
        try: from tools.execution_planner import resolve_task_plan
        except ModuleNotFoundError: from execution_planner import resolve_task_plan
        pointer=json.loads((Path(root)/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
        return resolve_task_plan(root,manifest,pointer['current_task'])
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-manifest", type=Path)
    parser.add_argument("--validate-policy", type=Path)
    parser.add_argument('--require-current-schema', action='store_true')
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        if args.validate_policy:
            load_jev_policy(args.validate_policy)
        if args.audit_manifest:
            manifest=json.loads(args.audit_manifest.read_text(encoding='utf-8'))
            if args.require_current_schema and manifest.get('schema_version') not in {2,3}:
                raise CheckpointError('current thin-envelope terminal requires Jev manifest schema 2')
            resolved_plan = resolve_terminal_audit_plan(args.repo,manifest)
            audit_manifest(manifest,resolved_plan=resolved_plan,root=args.repo)
            if manifest.get('schema_version') == 3:
                import subprocess
                root = args.repo.resolve(); review = manifest['terminal_path_review']
                pointer = json.loads((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf8'))
                if (pointer.get('task_id') != manifest['task_id'] or pointer.get('base_commit') != manifest['base_commit']
                        or pointer.get('current_task', {}).get('input_blob') != manifest['authorized_input_blob']):
                    raise CheckpointError('focused terminal review differs from canonical task authority')
                # The pause verifier already checks physical or exact sparse Git
                # bytes, index/checkpoint identities and the full source inventory.
                bindings = {} if review.get('kind') == 'USER_PAUSE_BLOCKED' else review['source_bindings']
                for relative, binding in bindings.items():
                    if not isinstance(binding,dict): raise CheckpointError('focused review source binding malformed')
                    if (not isinstance(relative,str) or Path(relative).is_absolute() or '\\' in relative
                            or ':' in relative or '..' in Path(relative).parts):
                        raise CheckpointError('focused terminal review source outside repo')
                    source = root/relative
                    if not source.is_file() or source.is_symlink():
                        raise CheckpointError('focused terminal review source missing')
                    raw = source.read_bytes()
                    if binding.get('hash_mode') == 'UTF8_LF': raw = raw.replace(b'\r\n',b'\n')
                    elif binding.get('hash_mode') != 'RAW_BYTES': raise CheckpointError('focused review hash mode invalid')
                    if hashlib.sha256(raw).hexdigest() != binding.get('sha256'):
                        raise CheckpointError('focused terminal review source changed: '+relative)
                changed = set(subprocess.check_output(['git','diff','--name-only',manifest['base_commit'],'--'],cwd=root,text=True).splitlines())
                transport = {'CENTRAL/ACTIVE_JOB_CONTRACT.json','CENTRAL/MAINLINE_AUTHORIZATION.json',
                             'CENTRAL/CURRENT_STATUS.md','CENTRAL/ARCHITECTURE_REVIEW_STATE.json',
                             'RESULTS/'+manifest['task_id']+'.json'}
                if changed-transport-set(review['source_bindings']):
                    raise CheckpointError('focused terminal review omitted task source/authority effects')
    except (OSError, json.JSONDecodeError, CheckpointError) as error:
        parser.error(str(error))
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
