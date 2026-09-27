import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CandidateAutonomyContractTests(unittest.TestCase):
    def test_candidate_lifecycle_is_autonomous_but_freeze_remains_reserved(self):
        contract = json.loads((ROOT / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").read_text(encoding="utf-8"))

        self.assertEqual("RESEARCH_CANDIDATE", contract["incumbent"]["maturity"])
        self.assertTrue(any("Freeze" in decision for decision in contract["reserved_user_decisions"]))
        self.assertFalse(any("Candidate promotion" in decision for decision in contract["reserved_user_decisions"]))

    def test_workspace_policy_preserves_candidate_evidence_without_a_promotion_gate(self):
        policy = (ROOT / "CENTRAL" / "WORKSPACE_POLICY.md").read_text(encoding="utf-8")

        self.assertIn("Candidate creation, modification, comparison, combination", policy)
        self.assertIn("Freeze alone remains user-owned", policy)
        self.assertNotIn("The user alone decides Candidate promotion", policy)


if __name__ == "__main__":
    unittest.main()
