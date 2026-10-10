import json
import unittest
from pathlib import Path
from tools.job_authority import load_effective_authority, preserved_terminal_contract

from tools.jev_checkpoints import (
    CHECKPOINTS,
    DATA_READINESS_FIELDS,
    MODEL_READINESS_FIELDS,
    CheckpointError,
    audit_manifest,
    evaluate_checkpoint,
    fingerprint_input,
    load_jev_policy,
    review_next_actions,
)


ROOT = Path(__file__).resolve().parents[1]


def complete_manifest():
    records = []
    for name, spec in CHECKPOINTS.items():
        records.append(
            {
                "checkpoint": name,
                "decision_class": spec["decision_class"],
                "risk_level": spec["risk_level"],
                "state": "SKIPPED",
                "jev_invoked": False,
                "input_scope": "test fixture only",
                "input_evidence_hashes_or_compact_fingerprint": {"sha256": "a" * 64},
                "input_fingerprint": "a" * 64,
                "result": None,
                "confidence_or_uncertainty": None,
                "deterministic_facts": {"fixture": True},
                "advisory_effect": "NONE",
                "override_or_fallback": "DETERMINISTIC_FALLBACK",
                "material_effect": False,
                "skip_reason": "jev_unavailable",
            }
        )
    return {
        "schema_version": 1,
        "task_id": "TEST-TASK",
        "plausible_next_step": True,
        "checkpoints": records,
        "model_readiness": {key: "UNKNOWN" for key in MODEL_READINESS_FIELDS},
        "data_readiness": {
            key: ({"PIT_PROXY_RESEARCH_ONLY": "MATERIAL_TO_INTERPRETATION"} if key == "gap_impact_classification" else "UNKNOWN")
            for key in DATA_READINESS_FIELDS
        },
        "next_runtime_recommendation": {
            "next_task_type": "bounded_governance_followup",
            "gpt_coordinator_model_class": "Sol",
            "gpt_reasoning_level": "high",
            "codex_execution_profile": "high_reasoning_governance",
            "rationale": "fixture recommendation",
            "context_scope": ["CENTRAL/CURRENT_STATUS.md"],
            "cold_paths_to_avoid": ["DATA/Initials/"],
            "expected_workload": "semantic",
            "escalation_condition": "scope changes materially",
            "jev_start_and_decision_classes": ["TASK_START_CONTEXT"],
            "supporting_evidence_hashes": {},
            "advisory_only": True,
        },
    }


class JevCheckpointTests(unittest.TestCase):
    def test_user_pause_blocked_requires_verified_git_receipt_and_never_bypasses_complete(self):
        from tests.test_execution_planner import UserPauseBlockedTerminalTests
        fixture = UserPauseBlockedTerminalTests(); fixture.setUp()
        try:
            manifest = fixture.manifest
            manifest['terminal_path_review'] = {
                'kind': 'USER_PAUSE_BLOCKED', 'task_id': fixture.task,
                'input_blob': fixture.input, 'base_commit': fixture.pause,
                'result': 'PASS', 'unresolved_findings': 0,
                'source_bindings': fixture.receipt['source_effect_inventory']}
            audit_manifest(manifest, root=fixture.root, resolved_plan=fixture.plan)
            manifest['status'] = 'COMPLETE'
            with self.assertRaises(CheckpointError):
                audit_manifest(manifest, root=fixture.root, resolved_plan=fixture.plan)
            manifest['status'] = 'BLOCKED'; manifest.pop('user_pause_blocked')
            with self.assertRaises(CheckpointError):
                audit_manifest(manifest, root=fixture.root, resolved_plan=fixture.plan)
        finally: fixture.doCleanups()

    def test_preserved_terminal_contract_git_blob_matches_raw_reference(self):
        import hashlib, subprocess
        pointer = json.loads((ROOT / 'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf-8'))
        reference = pointer['prior_terminal_reference']
        raw = subprocess.check_output(['git', 'show', ':' + reference['path']], cwd=ROOT)
        self.assertEqual(reference['sha256'], hashlib.sha256(raw).hexdigest(),
                         'fresh checkout must retain the exact historical contract bytes')

    def test_single_lawful_next_action_still_invokes_jev(self):
        calls=[]
        def adviser(payload):
            calls.append(payload)
            return {'result':{'choice':'A0_DO_NOW'},'confidence':.4}
        record=review_next_actions(actions=[{'task_id':'NEXT','goal':'Check accounting','fingerprint':'f'}],
                                   evidence_hashes={'report':'1'*64},adviser=adviser)
        self.assertEqual(1,len(calls))
        self.assertEqual({'NEXT':'DO_NOW'},record['dispositions'])

    def test_jev_cannot_close_a_path_without_prior_closure_proof(self):
        record=review_next_actions(actions=[{'task_id':'NEXT','goal':'Check accounting','fingerprint':'f'}],
                                   evidence_hashes={},adviser=lambda _: {'result':{'choice':'A0_CLOSED_BY_EVIDENCE'}})
        self.assertEqual('SKIPPED',record['state'])
        self.assertEqual('malformed_output',record['skip_reason'])

    def test_new_manifest_requires_next_review_even_for_unique_path(self):
        manifest=complete_manifest(); manifest['schema_version']=2
        review=next(r for r in manifest['checkpoints'] if r['checkpoint']=='NEXT_TASK_REVIEW')
        review['skip_reason']='deterministic_unique_answer'
        with self.assertRaisesRegex(CheckpointError,'mandatory next-task review'):
            audit_manifest(manifest)

    def test_preserved_legacy_manifest_still_validates_without_new_checkpoint(self):
        manifest=complete_manifest()
        manifest['checkpoints']=[r for r in manifest['checkpoints'] if r['checkpoint']!='NEXT_TASK_REVIEW']
        audit_manifest(manifest)
        manifest['schema_version']=2
        with self.assertRaisesRegex(CheckpointError,'checkpoint coverage'):
            audit_manifest(manifest)

    def test_low_confidence_low_risk_advice_is_retained_with_uncertainty(self):
        record = evaluate_checkpoint(
            checkpoint="TASK_START_CONTEXT",
            input_scope={"paths": ["README.md"]},
            evidence_hashes={"README.md": "1" * 64},
            deterministic_facts={"lawful_path": "incremental_read"},
            adviser=lambda _: {"result": "prioritize README", "confidence": 0.42},
        )

        self.assertEqual("INVOKED", record["state"])
        self.assertEqual(0.42, record["confidence_or_uncertainty"])
        self.assertEqual("ADVISORY_MAY_INFORM_ROUTING", record["advisory_effect"])
        self.assertTrue(record["jev_invoked"])

    def test_high_risk_advice_is_triage_only_and_cannot_authorize_action(self):
        record = evaluate_checkpoint(
            checkpoint="CLEANUP_QUARANTINE_TRIAGE",
            input_scope={"items": ["unique-evidence"]},
            evidence_hashes={"manifest": "2" * 64},
            deterministic_facts={"approval_required": True},
            adviser=lambda _: {"result": "delete it", "confidence": 0.99, "authorizes_deletion": True},
        )

        self.assertEqual("FLAG_OR_TRIAGE_ONLY", record["advisory_effect"])
        self.assertEqual("DETERMINISTIC_WINS", record["override_or_fallback"])
        self.assertIn("authorizes_deletion", record["deterministic_facts"]["rejected_advisory_fields"])

    def test_exact_deterministic_conflict_wins_over_jev(self):
        record = evaluate_checkpoint(
            checkpoint="MODEL_READINESS",
            input_scope={"candidate": "C1"},
            evidence_hashes={"lineage": "3" * 64},
            deterministic_facts={"pit_status": "PIT_PROXY_RESEARCH_ONLY"},
            adviser=lambda _: {"result": "PIT certified", "confidence": 0.91},
            deterministic_conflict=True,
        )

        self.assertEqual("DETERMINISTIC_WINS", record["override_or_fallback"])
        self.assertEqual("ADVISORY_RETAINED_NONAUTHORITATIVE", record["advisory_effect"])

    def test_unavailable_or_malformed_adviser_uses_nonblocking_fallback(self):
        unavailable = evaluate_checkpoint(
            checkpoint="MULTI_PATH_NEXT_ACTION", input_scope={"paths": ["a", "b"]},
            evidence_hashes={}, deterministic_facts={"both_lawful": True}, adviser=None,
        )
        malformed = evaluate_checkpoint(
            checkpoint="MULTI_PATH_NEXT_ACTION", input_scope={"paths": ["a", "b"]},
            evidence_hashes={}, deterministic_facts={"both_lawful": True}, adviser=lambda _: {"confidence": 4},
        )

        self.assertEqual("jev_unavailable", unavailable["skip_reason"])
        self.assertEqual("malformed_output", malformed["skip_reason"])
        self.assertEqual("DETERMINISTIC_FALLBACK", malformed["override_or_fallback"])

    def test_identical_class_and_evidence_reuses_cached_result(self):
        calls = []
        cache = {}
        args = {
            "checkpoint": "TASK_START_CONTEXT",
            "input_scope": {"files": ["README.md"]},
            "evidence_hashes": {"README.md": "4" * 64},
            "deterministic_facts": {"scope": "bounded"},
            "adviser": lambda _: (calls.append(1) or {"result": "read README", "confidence": 0.7}),
            "cache": cache,
        }
        first = evaluate_checkpoint(**args)
        second = evaluate_checkpoint(**args)

        self.assertEqual("INVOKED", first["state"])
        self.assertEqual("REUSED", second["state"])
        self.assertEqual(1, len(calls))
        self.assertEqual(first["result"], second["result"])

    def test_changed_evidence_invalidates_cached_result(self):
        calls = []
        cache = {}
        common = {
            "checkpoint": "TASK_START_CONTEXT",
            "input_scope": {"files": ["README.md"]},
            "deterministic_facts": {},
            "adviser": lambda _: (calls.append(1) or {"result": "read README", "confidence": 0.7}),
            "cache": cache,
        }
        evaluate_checkpoint(**common, evidence_hashes={"README.md": "5" * 64})
        changed = evaluate_checkpoint(**common, evidence_hashes={"README.md": "6" * 64})

        self.assertEqual("INVOKED", changed["state"])
        self.assertEqual(2, len(calls))

    def test_changed_deterministic_facts_invalidate_cached_result(self):
        calls = []
        cache = {}
        common = {
            "checkpoint": "TASK_START_CONTEXT",
            "input_scope": {"files": ["README.md"]},
            "evidence_hashes": {},
            "adviser": lambda _: (calls.append(1) or {"result": "read README", "confidence": 0.7}),
            "cache": cache,
        }
        evaluate_checkpoint(**common, deterministic_facts={"gate": "A"})
        changed = evaluate_checkpoint(**common, deterministic_facts={"gate": "B"})

        self.assertEqual("INVOKED", changed["state"])
        self.assertEqual(2, len(calls))

    def test_skip_must_name_an_explicit_reason_and_keep_deterministic_fallback(self):
        record = evaluate_checkpoint(
            checkpoint="BLOCKED_PRECHECK", input_scope={"blocker": "CI pending"},
            evidence_hashes={}, deterministic_facts={"retry_possible": True},
            skip_reason="deterministic_unique_answer",
        )
        self.assertEqual("SKIPPED", record["state"])
        self.assertEqual("deterministic_unique_answer", record["skip_reason"])
        self.assertEqual("DETERMINISTIC_FALLBACK", record["override_or_fallback"])

    def test_manifest_requires_every_lifecycle_checkpoint(self):
        manifest = complete_manifest()
        manifest["checkpoints"].pop()
        with self.assertRaisesRegex(CheckpointError, "checkpoint coverage"):
            audit_manifest(manifest)

    def test_manifest_keeps_readiness_dimensions_independent(self):
        manifest = complete_manifest()
        manifest["data_readiness"].pop("pit_certified")
        with self.assertRaisesRegex(CheckpointError, "pit_certified"):
            audit_manifest(manifest)

    def test_manifest_requires_next_runtime_recommendation_for_plausible_next_step(self):
        manifest = complete_manifest()
        manifest["next_runtime_recommendation"].pop("context_scope")
        with self.assertRaisesRegex(CheckpointError, "context_scope"):
            audit_manifest(manifest)

    def test_policy_load_has_no_universal_confidence_permission_gate(self):
        policy = load_jev_policy(ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json")
        self.assertIsNone(policy["confidence"].get("universal_threshold"))
        self.assertEqual("metadata_only", policy["confidence"]["semantics"])

    def test_job4_or_job45_preserves_completed_job3_incumbent(self):
        contract = json.loads((ROOT / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").read_text(encoding="utf-8"))
        authorization = json.loads((ROOT / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").read_text(encoding="utf-8"))
        if contract.get('schema_version') == 3:
            authority = load_effective_authority(ROOT)
            self.assertIn(contract['status'], {'ACTIVE','COMPLETE','BLOCKED','FAILED'})
            if contract['status']=='ACTIVE':
                self.assertEqual(contract['task_id'], authorization['active_task_id'])
            elif contract['status']=='COMPLETE':
                self.assertFalse(authorization.get('active_task_id'))
                self.assertEqual(contract['task_id'],authorization['last_completed_task_id'])
            else:
                self.assertFalse(authorization.get('active_task_id'))
                self.assertEqual(contract['task_id'],authorization['last_terminal_task_id'])
                self.assertEqual(contract['status'],authorization['last_terminal_task_status'])
            self.assertEqual(contract['task_id'], contract['current_task']['task_id'])
            self.assertEqual(contract['mainline_job'], authority['job'])
            contract = preserved_terminal_contract(ROOT, contract)
            authorization = json.loads((ROOT / 'HISTORY/decisions/2026-10-01-govauto2-incumbent-authorization.json').read_text(encoding='utf-8'))
        self.assertIn(contract["status"], {"ACTIVE", "COMPLETE", "BLOCKED", "FAILED"})
        self.assertEqual(contract["task_id"], contract["contract_id"])
        self.assertIn(contract["mainline_job"], {"JOB4", "JOB4_5"})
        self.assertEqual(contract["mainline_job"], authorization["mainline_job"])
        self.assertEqual("FRONT_MIDDLE_BACK", contract["incumbent"]["candidate_id"])
        self.assertEqual("NOT_FROZEN", contract["incumbent"]["freeze_status"])
        self.assertTrue(authorization["job4_authorized"])
        self.assertEqual(contract["mainline_job"] == "JOB4_5", authorization["job4_5_authorized"])
        if contract["status"] == "ACTIVE":
            self.assertEqual(contract["task_id"], authorization["active_task_id"])
        else:
            governance_reopen = contract.get("governance_reopen", {})
            if governance_reopen.get("status") == "ACTIVE":
                self.assertEqual(governance_reopen["task_id"], authorization["active_task_id"])
                self.assertEqual("PRESERVED_PENDING_USER_DECISION", governance_reopen["research_decision"])
            else:
                self.assertFalse(authorization.get("active_task_id"))
            if contract["status"] == "COMPLETE":
                expected_completed = (governance_reopen["task_id"]
                                      if governance_reopen.get("status") == "COMPLETE" else contract["task_id"])
                self.assertEqual(expected_completed, authorization["last_completed_task_id"])
                if governance_reopen:
                    self.assertEqual("PRESERVED_PENDING_USER_DECISION", governance_reopen.get("research_decision"))
            elif contract["status"] == "BLOCKED":
                self.assertEqual(contract["task_id"], authorization["last_terminal_task_id"])
                self.assertEqual("BLOCKED", authorization["last_terminal_task_status"])

    def test_job4_or_job45_keeps_freeze_and_2026_closed(self):
        authorization = json.loads((ROOT / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").read_text(encoding="utf-8"))

        self.assertNotIn("job3_5_authorized", authorization)
        self.assertTrue(authorization["job4_authorized"])
        self.assertIn(authorization["mainline_job"], {"JOB4", "JOB4_5"})
        if authorization['mainline_job'] == 'JOB4_5':
            self.assertTrue(authorization['job4_5_authorized'])
        # A prior-Job reopen preserves historical authorization. Active Job
        # selection is independently enforced by the thin pointer/authority.
        authority = load_effective_authority(ROOT)
        self.assertEqual(authorization['mainline_job'], authority['job'])
        self.assertFalse(authorization["freeze_authorized"])
        self.assertFalse(authorization["uses_2026_outcomes"])
        current = (ROOT / "CENTRAL" / "CURRENT_STATUS.md").read_text(encoding="utf-8")
        contract = json.loads((ROOT / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").read_text(encoding="utf-8"))
        if contract.get('schema_version') == 3:
            self.assertIn(contract['status'], {'ACTIVE','COMPLETE','BLOCKED','FAILED'})
            if contract['status']=='ACTIVE':
                self.assertEqual(contract['task_id'], authorization['active_task_id'])
            elif contract['status']=='COMPLETE':
                self.assertFalse(authorization.get('active_task_id'))
                self.assertEqual(contract['task_id'],authorization['last_completed_task_id'])
            else:
                self.assertFalse(authorization.get('active_task_id'))
                self.assertEqual(contract['task_id'],authorization['last_terminal_task_id'])
                self.assertEqual(contract['status'],authorization['last_terminal_task_status'])
            self.assertIn(contract['task_id'], current)
            expected_token = contract['current_task']['terminal_status_sync_token']
            self.assertTrue(expected_token)
            if contract['status'] != 'ACTIVE':
                self.assertIn(expected_token, current)
            historical = preserved_terminal_contract(ROOT, contract)
            self.assertFalse(historical['uses_2026_outcomes'])
            return
        reopen = contract.get("governance_reopen", {})
        terminal_scope = reopen if reopen.get("status") == "COMPLETE" else contract
        expected_token = terminal_scope["terminal_status_sync_token"]
        self.assertTrue(expected_token)
        self.assertIn(expected_token, current.split("## Next Gate", 1)[1])
        self.assertIn(contract["task_id"], current)
        if contract["status"] == "COMPLETE":
            self.assertIn(contract["phase"], current)

    def test_fingerprint_is_stable_under_object_key_order(self):
        first = fingerprint_input("TASK_START_CONTEXT", {"b": 2, "a": 1}, {"x": "7" * 64})
        second = fingerprint_input("TASK_START_CONTEXT", {"a": 1, "b": 2}, {"x": "7" * 64})
        self.assertEqual(first, second)
        self.assertEqual(64, len(first))


class IndependentTerminalOverlayTests(unittest.TestCase):
    def test_cli_resolves_embedded_overlay_plan_without_rebuilding_it(self):
        from unittest.mock import patch
        from tools import jev_checkpoints as jc
        root,m,p,_=self.fixture()
        with patch('tools.execution_planner.resolve_task_plan',return_value=p) as resolve:
            self.assertIs(p,jc.resolve_terminal_audit_plan(root,m))
        resolve.assert_called_once()

    def fixture(self):
        import tempfile
        from unittest.mock import patch
        temp=tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup); root=Path(temp.name)
        (root/'CENTRAL').mkdir()
        proof={'dispatch_lock_commit':'lock','bounded_repair_terminal_review_overlay_grant':'exact'}
        (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps({'current_task':proof}),encoding='utf8')
        sealed={'science.json':{'hash_mode':'RAW_BYTES','sha256':'a'*64}}
        extra={'tools/retry_guard.py','tests/test_bounded_retry_routing.py','tools/execution_planner.py',
            'tests/test_execution_planner.py','RESULTS/TASK.md'}
        fallback={'tools/jev_checkpoints.py','tests/test_jev_checkpoints.py'}
        plan={'binding':{'task_id':'TASK','input_blob':'input','base_commit':'base','executor_thread_id':'executor'},
            'units_by_id':{'A_R5_HELD_ROBUSTNESS_OUTCOME_REVIEW':{'outputs':['result']}},
            'ledger':{'units':{'A_R5_HELD_ROBUSTNESS_OUTCOME_REVIEW':{'state':'DONE',
                'outputs':{'result':{'status':'PASS','unresolved_findings':0,'source_bindings':sealed}}}}}}
        manifest={'schema_version':3,'task_id':'TASK','status':'COMPLETE','authorized_input_blob':'input',
            'base_commit':'base','executor_thread_id':'executor','execution_plan':plan,
            'frozen_v62':{'accepted_done':42},'scientific_execution_count':4,
            'terminal_review_overlay_proof':proof,
            'terminal_path_review':{'kind':'INDEPENDENT_TERMINAL_OVERLAY','task_id':'TASK','input_blob':'input',
                'base_commit':'base','result':'PASS','unresolved_findings':0,'material_effect':False,'read_only':True,
                'native_runtime':{'source':'NATIVE_TURN_CONTEXT','turn_id':'native-turn','thread_id':'independent-child',
                    'parent_thread_id':'executor','agent_path':'/root/reviewer'},
                'source_bindings':{**sealed,**{p:{'hash_mode':'UTF8_LF','sha256':'b'*64} for p in extra|fallback}}}}
        authority={'overlay':{'terminal_review_scope':{'add_exact_missing_bindings':list(extra)}},
            'fallback_paths':fallback}
        mock=self.enterContext(patch('tools.execution_planner.verify_terminal_review_overlay_authority',return_value=authority))
        return root,manifest,plan,mock

    def test_exact_read_only_overlay_preserves_sealed_unit(self):
        import copy
        root,m,p,mock=self.fixture(); before=copy.deepcopy(p)
        audit_manifest(m,resolved_plan=p,root=root); self.assertEqual(before,p)
        mock.assert_called_once_with(root,p,m['terminal_review_overlay_proof'])

    def test_noncomplete_foreign_runtime_scope_and_material_effect_reject(self):
        import copy
        root,m,p,_=self.fixture()
        changes=[('status','BLOCKED'),('status','RUNNING'),('authorized_input_blob','foreign'),
            ('base_commit','foreign'),('executor_thread_id','foreign'),('scientific_execution_count',5)]
        for key,value in changes:
            bad=copy.deepcopy(m); bad[key]=value
            with self.subTest(key=key,value=value),self.assertRaises(CheckpointError): audit_manifest(bad,resolved_plan=p,root=root)
        for key,value in [('material_effect',True),('read_only',False),('unresolved_findings',1)]:
            bad=copy.deepcopy(m); bad['terminal_path_review'][key]=value
            with self.subTest(key=key),self.assertRaises(CheckpointError): audit_manifest(bad,resolved_plan=p,root=root)
        for key,value in [('thread_id','executor'),('parent_thread_id','foreign'),('turn_id',''),('source','ROUTE_LABEL')]:
            bad=copy.deepcopy(m); bad['terminal_path_review']['native_runtime'][key]=value
            with self.subTest(native=key),self.assertRaises(CheckpointError): audit_manifest(bad,resolved_plan=p,root=root)
        for mode in ('missing','extra','changed'):
            bad=copy.deepcopy(m); bindings=bad['terminal_path_review']['source_bindings']
            if mode=='missing': bindings.pop('tools/retry_guard.py')
            elif mode=='extra': bindings['new-science.json']={'sha256':'c'*64,'hash_mode':'RAW_BYTES'}
            else: bindings['science.json']['sha256']='c'*64
            with self.subTest(scope=mode),self.assertRaises(CheckpointError): audit_manifest(bad,resolved_plan=p,root=root)
        bad=copy.deepcopy(p); bad['ledger']['units']['A_R5_HELD_ROBUSTNESS_OUTCOME_REVIEW']['state']='READY'
        with self.assertRaises(CheckpointError): audit_manifest(m,resolved_plan=bad,root=root)
        with self.assertRaises(CheckpointError): audit_manifest(m)


if __name__ == "__main__":
    unittest.main()
