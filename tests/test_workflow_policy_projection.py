import json
import tempfile
import unittest
from pathlib import Path

from tools.workflow_policy_projection import ProjectionError, verify


ROOT = Path(__file__).resolve().parents[1]


class WorkflowProjectionTests(unittest.TestCase):
    def test_checked_in_projection_matches_canonical_policy(self):
        self.assertEqual("PASS", verify(ROOT)["status"])

    def test_changed_policy_or_machine_map_fails_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "CENTRAL").mkdir()
            for name in ("WORKSPACE_POLICY.md", "SKILL_ROUTING_POLICY.json", "AI_RUNTIME_LEVELS.json"):
                (root / "CENTRAL" / name).write_bytes((ROOT / "CENTRAL" / name).read_bytes())
            policy = root / "CENTRAL" / "WORKSPACE_POLICY.md"
            policy.write_text(policy.read_text(encoding="utf-8").replace('"LEVEL_1"', '"LEVEL_2"', 1), encoding="utf-8")
            with self.assertRaisesRegex(ProjectionError, "fingerprint drift"):
                verify(root)
            policy.write_bytes((ROOT / "CENTRAL" / "WORKSPACE_POLICY.md").read_bytes())
            route = root / "CENTRAL" / "SKILL_ROUTING_POLICY.json"
            payload = json.loads(route.read_text(encoding="utf-8"))
            payload["work_unit_routing"]["profiles_low_to_high"].append("ASTRA_MAX")
            route.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ProjectionError, "automatic runtime profiles drift"):
                verify(root)
            payload["work_unit_routing"]["profiles_low_to_high"].pop()
            payload["work_unit_routing"]["nonautomatic_profiles"].remove("PRO")
            route.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ProjectionError, "nonautomatic runtime profiles drift"):
                verify(root)
            payload["work_unit_routing"]["nonautomatic_profiles"].append("PRO")
            payload["reserved_gates"].remove("unique_evidence_deletion")
            route.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ProjectionError, "reserved decision gates drift"):
                verify(root)

    def test_runtime_floor_and_model_mapping_drift_fails_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'CENTRAL').mkdir()
            for name in ('WORKSPACE_POLICY.md', 'SKILL_ROUTING_POLICY.json', 'AI_RUNTIME_LEVELS.json'):
                (root / 'CENTRAL' / name).write_bytes((ROOT / 'CENTRAL' / name).read_bytes())
            route = root / 'CENTRAL/SKILL_ROUTING_POLICY.json'
            original = json.loads(route.read_text(encoding='utf-8'))
            for key, delta in [('task_floors', {'architecture':'ASTRA_HIGH'}),
                               ('runtime_mapping', {'SOL_HIGH':['gpt-6-sol','high']})]:
                payload = json.loads(json.dumps(original))
                payload['work_unit_routing'][key].update(delta)
                route.write_text(json.dumps(payload), encoding='utf-8')
                with self.assertRaisesRegex(ProjectionError, key + ' projection drift'):
                    verify(root)


if __name__ == "__main__":
    unittest.main()
