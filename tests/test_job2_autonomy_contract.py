import json
import unittest
from pathlib import Path
from tools.job_authority import load_effective_authority
from tools.job_controller import resolve_supervisor_action


ROOT = Path(__file__).resolve().parents[1]


class CandidateAutonomyContractTests(unittest.TestCase):
    def test_candidate_lifecycle_is_autonomous_but_freeze_remains_reserved(self):
        authority=load_effective_authority(ROOT)
        state={'status':'READY','task_id':'T','mainline_job':authority['job'],
               'input_hash':'a','expected_input_hash':'a','base_commit':'b','expected_base_commit':'b'}
        self.assertEqual('START_READY',resolve_supervisor_action(state,authority,
                         {'research_baseline_adoption':True,'evidence_dominant':True})['action'])
        self.assertEqual('USER_GATE',resolve_supervisor_action(state,authority,
                         {'freeze_or_production':True})['action'])

    def test_workspace_policy_preserves_candidate_evidence_without_a_promotion_gate(self):
        policy = (ROOT / "CENTRAL" / "WORKSPACE_POLICY.md").read_text(encoding="utf-8")

        self.assertIn("Candidate creation, modification, comparison, combination", policy)
        self.assertIn("Freeze alone remains user-owned", policy)
        self.assertNotIn("The user alone decides Candidate promotion", policy)


if __name__ == "__main__":
    unittest.main()
