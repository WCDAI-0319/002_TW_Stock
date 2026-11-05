import json
import unittest
from unittest.mock import patch
from pathlib import Path

from tools.jev_adapter import JevUnavailable
from tools.jev_checkpoints import CheckpointError
from tools.work_unit_router import (PROFILES, TASK_FLOORS, ReuseHandle, WorkUnit,
                                    minimum_floor, route_work_unit, routing_manifest)


TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"


def unit(name="W1A", **changes):
    values = dict(work_unit_id=name, parent_task_id=TASK, goal="Audit exact coverage",
                  task_type="bounded_semantic", lineage="DSM", domain="coverage",
                  scope_paths=(f"{name}.json",))
    values.update(changes)
    return WorkUnit(**values)


def unavailable(_):
    raise JevUnavailable("CREDENTIALS_UNAVAILABLE")


class WorkUnitRouterTests(unittest.TestCase):
    def test_pro_receipt_cannot_alias_sealed_level_six(self):
        receipt = {'source':'HOST_RUNTIME_PROBE', 'available':True, 'mode':'pro',
                   'model':'gpt-6-astra', 'reasoning':'xhigh'}
        for unseal in (False, True):
            approval = {'parent_task_id':TASK, 'work_unit_id':'W1A', 'profile':'PRO',
                        'authority':'EXPLICIT_USER_COMMAND', 'unseal':unseal}
            with self.subTest(unseal=unseal), self.assertRaisesRegex(CheckpointError, 'sealed'):
                route_work_unit(unit(), adviser=unavailable, continuing_owner_handle='/root',
                    user_runtime_override='PRO', user_runtime_authorization=approval,
                    verified_runtime=receipt)

    def test_exact_canonical_unseal_receipt_is_distinct_from_pro_alias(self):
        approval = {'parent_task_id':TASK, 'work_unit_id':'W1A', 'profile':'ASTRA_XHIGH',
                    'authority':'EXPLICIT_USER_COMMAND', 'unseal':True}
        result = route_work_unit(unit(), adviser=unavailable, continuing_owner_handle='/root',
            user_runtime_override='ASTRA_XHIGH', user_runtime_authorization=approval,
            verified_runtime={'source':'HOST_RUNTIME_PROBE', 'available':True,
                              'model':'gpt-6-astra', 'reasoning':'xhigh'})
        self.assertTrue(result['effective_model_and_reasoning']['verified'])

    def test_policy_matches_router_floor_contract(self):
        policy = json.loads((Path(__file__).resolve().parents[1] / "CENTRAL" / "SKILL_ROUTING_POLICY.json").read_text(encoding="utf-8"))["work_unit_routing"]
        self.assertEqual(list(PROFILES), policy["profiles_low_to_high"])
        self.assertEqual(TASK_FLOORS, policy["task_floors"])

    def test_mechanical_and_fixed_replay_floor(self):
        self.assertEqual("LUNA_MEDIUM", minimum_floor(unit(task_type="mechanical"))[0])
        self.assertEqual("TERRA_MEDIUM", minimum_floor(unit(task_type="fixed_replay"))[0])

    def test_semantic_and_architecture_escalation(self):
        self.assertEqual("SOL_XHIGH", minimum_floor(unit(semantic_ambiguity=True))[0])
        self.assertEqual("SOL_XHIGH", minimum_floor(unit(task_type="hard_causal"))[0])
        self.assertEqual("SOL_XHIGH", minimum_floor(unit(interaction_depth=3))[0])
        self.assertEqual("SOL_XHIGH", minimum_floor(unit(evidence_conflict=True))[0])
        self.assertEqual("SOL_XHIGH", minimum_floor(unit(task_type="architecture"))[0])
        self.assertEqual("SOL_XHIGH", minimum_floor(unit(task_type="architecture_ceiling"))[0])

    def test_jev_unavailable_never_downgrades_architecture(self):
        routed = route_work_unit(unit(task_type="architecture"), adviser=unavailable,
                                 new_agent_reason="prior_unavailable", baton_pointer="baton.json")
        self.assertEqual("jev_unavailable", routed["jev_checkpoint"]["skip_reason"])
        self.assertEqual("SOL_XHIGH", routed["requested_profile"])
        self.assertFalse(routed["effective_model_and_reasoning"]["verified"])

    def test_jev_below_floor_is_rejected_and_legal_choice_applies(self):
        bad = lambda _: {"result": {"choice": "TERRA_MEDIUM"}, "confidence": 0.9}
        good = lambda _: {"result": {"choice": "SOL_XHIGH"}, "confidence": 0.7}
        common = dict(new_agent_reason="independent_domain", baton_pointer="baton.json")
        self.assertEqual("SOL_HIGH", route_work_unit(unit(), adviser=bad, **common)["requested_profile"])
        self.assertEqual("SOL_XHIGH", route_work_unit(unit(), adviser=good, **common)["requested_profile"])

    def test_user_override_precedes_jev_and_records_floor_exception(self):
        advice = lambda _: {"result": {"choice": "SOL_MAX"}, "confidence": 0.8}
        routed = route_work_unit(unit(task_type="architecture"), adviser=advice,
                                 user_runtime_override="TERRA_MEDIUM",
                                 new_agent_reason="independent_review", baton_pointer="baton.json")
        self.assertEqual("TERRA_MEDIUM", routed["requested_profile"])
        self.assertTrue(routed["downgrade_allowed"])
        self.assertEqual("USER_RUNTIME_OVERRIDE", routed["deterministic_override"])

    def test_nonautomatic_profiles_require_exact_user_command(self):
        for profile in ("ASTRA_XHIGH", "ASTRA_MAX", "PRO"):
            with self.subTest(profile=profile):
                with self.assertRaisesRegex(CheckpointError, "exact work-unit user command"):
                    route_work_unit(unit(), adviser=unavailable, continuing_owner_handle="/root",
                                    user_runtime_override=profile)
                routed = route_work_unit(
                    unit(), adviser=unavailable, continuing_owner_handle="/root",
                    user_runtime_override=profile,
                    user_runtime_authorization={"parent_task_id": TASK, "work_unit_id": "W1A", "profile": profile,
                                                "authority": "EXPLICIT_USER_COMMAND", "unseal": profile == 'ASTRA_XHIGH'},
                )
                self.assertEqual(profile, routed["requested_profile"])

    def test_runtime_label_does_not_claim_effective_switch(self):
        routed = route_work_unit(unit(), adviser=unavailable, continuing_owner_handle="/root")
        self.assertIsNone(routed["effective_model_and_reasoning"]["model"])
        with self.assertRaisesRegex(CheckpointError, "successful host capability probe"):
            route_work_unit(unit(), adviser=unavailable, continuing_owner_handle="/root",
                            verified_runtime={"model": "gpt-6-luna", "reasoning": "low"})
        with self.assertRaisesRegex(CheckpointError, "does not match verified capability"):
            route_work_unit(unit(), adviser=unavailable, continuing_owner_handle="/root",
                            verified_runtime={"model": "gpt-6-luna", "reasoning": "low",
                                              "source": "HOST_RUNTIME_PROBE", "available": True})
        verified = route_work_unit(unit(), adviser=unavailable, continuing_owner_handle="/root",
                                   verified_runtime={"model": "gpt-6.1-sol", "reasoning": "high",
                                                     "source": "HOST_RUNTIME_PROBE", "available": True})
        self.assertTrue(verified["effective_model_and_reasoning"]["verified"])

    def test_reuse_first_over_new_agent_request(self):
        handle = ReuseHandle("agent-123", "DSM", "coverage")
        routed = route_work_unit(unit(), handles=[handle], adviser=unavailable,
                                 new_agent_reason="prior_unavailable", baton_pointer="baton.json")
        self.assertTrue(routed["reused_agent_or_thread"])
        self.assertEqual("agent-123", routed["reuse_handle_or_baton_pointer"])
        self.assertIsNone(routed["new_agent_reason_if_any"])

    def test_continuing_owner_is_not_counted_as_resumed_or_new(self):
        routed = route_work_unit(unit(), continuing_owner_handle="/root", adviser=unavailable)
        stats = routing_manifest(TASK, [routed])["stats"]
        self.assertEqual(0, stats["reused_handle_count"])
        self.assertEqual(0, stats["new_agent_count"])
        self.assertEqual(1, stats["continuing_owner_count"])

    def test_untrustworthy_prior_requires_compact_baton(self):
        handle = ReuseHandle("agent-123", "DSM", "coverage", trustworthy=False)
        with self.assertRaisesRegex(CheckpointError, "compact baton"):
            route_work_unit(unit(), handles=[handle], adviser=unavailable,
                            new_agent_reason="prior_untrustworthy")

    def test_parallel_scopes_and_dependency_guard(self):
        common = dict(adviser=unavailable, new_agent_reason="independent_domain", baton_pointer="baton.json")
        first = route_work_unit(unit("A", parallel_with=("B",)), **common)
        second = route_work_unit(unit("B",domain='independent-review'),
                                 **{**common,'baton_pointer':'independent-review-baton.json'})
        manifest = routing_manifest(TASK, [first, second], compact_baton_bytes=100)
        self.assertEqual(2, manifest["stats"]["new_agent_count"])
        self.assertEqual([["A", "B"]], manifest["stats"]["independent_parallel_pairs"])
        second["scope_paths"] = first["scope_paths"]
        with self.assertRaisesRegex(CheckpointError, "share scope"):
            routing_manifest(TASK, [first, second])

    def test_existing_audit_catches_planner_bypassing_reuse(self):
        from tools import execution_planner as ep, gov_ai_routing_audit as audit
        root=Path(__file__).resolve().parents[1]
        self.assertEqual('PASS',audit.orchestration_conformance(root)['status'])
        real=ep._route_unit
        def old(root,binding,row,*,cache,routing_facts=None):
            return real(root,binding,row,cache=cache)
        with patch.object(ep,'_route_unit',side_effect=old),self.assertRaisesRegex(ValueError,'reuse'):
            audit.orchestration_conformance(root)


if __name__ == "__main__":
    unittest.main()
