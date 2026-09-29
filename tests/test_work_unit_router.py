import json
import unittest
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
    def test_policy_matches_router_floor_contract(self):
        policy = json.loads((Path(__file__).resolve().parents[1] / "CENTRAL" / "SKILL_ROUTING_POLICY.json").read_text(encoding="utf-8"))["work_unit_routing"]
        self.assertEqual(list(PROFILES), policy["profiles_low_to_high"])
        self.assertEqual(TASK_FLOORS, policy["task_floors"])

    def test_mechanical_and_fixed_replay_floor(self):
        self.assertEqual("LUNA_MEDIUM", minimum_floor(unit(task_type="mechanical"))[0])
        self.assertEqual("LUNA_MEDIUM", minimum_floor(unit(task_type="fixed_replay"))[0])

    def test_semantic_and_architecture_escalation(self):
        self.assertEqual("GPT_5_6_SOL_HIGH", minimum_floor(unit(semantic_ambiguity=True))[0])
        self.assertEqual("GPT_5_6_SOL_HIGH", minimum_floor(unit(task_type="hard_causal"))[0])
        self.assertEqual("GPT_6_SOL_HIGH", minimum_floor(unit(interaction_depth=3))[0])
        self.assertEqual("GPT_6_SOL_HIGH", minimum_floor(unit(evidence_conflict=True))[0])
        self.assertEqual("GPT_6_SOL_HIGH", minimum_floor(unit(task_type="architecture"))[0])
        self.assertEqual("GPT_6_SOL_HIGH", minimum_floor(unit(task_type="architecture_ceiling"))[0])

    def test_jev_unavailable_never_downgrades_architecture(self):
        routed = route_work_unit(unit(task_type="architecture"), adviser=unavailable,
                                 new_agent_reason="prior_unavailable", baton_pointer="baton.json")
        self.assertEqual("jev_unavailable", routed["jev_checkpoint"]["skip_reason"])
        self.assertEqual("GPT-6 Sol", routed["effective_model_and_reasoning"]["model"])
        self.assertEqual("High", routed["effective_model_and_reasoning"]["reasoning"])

    def test_jev_below_floor_is_rejected_and_legal_choice_applies(self):
        bad = lambda _: {"result": {"choice": "LUNA_MEDIUM"}, "confidence": 0.9}
        good = lambda _: {"result": {"choice": "GPT_6_SOL_HIGH"}, "confidence": 0.7}
        common = dict(new_agent_reason="independent_domain", baton_pointer="baton.json")
        self.assertEqual("GPT-5.6 Sol", route_work_unit(unit(), adviser=bad, **common)["effective_model_and_reasoning"]["model"])
        self.assertEqual("GPT-6 Sol", route_work_unit(unit(), adviser=good, **common)["effective_model_and_reasoning"]["model"])

    def test_user_override_precedes_jev_and_records_floor_exception(self):
        advice = lambda _: {"result": {"choice": "GPT_6_SOL_HIGH"}, "confidence": 0.8}
        routed = route_work_unit(unit(task_type="architecture"), adviser=advice,
                                 user_runtime_override="LUNA_MEDIUM",
                                 new_agent_reason="independent_review", baton_pointer="baton.json")
        self.assertEqual("GPT-6 Luna", routed["effective_model_and_reasoning"]["model"])
        self.assertTrue(routed["downgrade_allowed"])
        self.assertEqual("USER_RUNTIME_OVERRIDE", routed["deterministic_override"])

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
        second = route_work_unit(unit("B"), **common)
        manifest = routing_manifest(TASK, [first, second], compact_baton_bytes=100)
        self.assertEqual(2, manifest["stats"]["new_agent_count"])
        self.assertEqual([["A", "B"]], manifest["stats"]["independent_parallel_pairs"])
        second["scope_paths"] = first["scope_paths"]
        with self.assertRaisesRegex(CheckpointError, "share scope"):
            routing_manifest(TASK, [first, second])


if __name__ == "__main__":
    unittest.main()
