import unittest
from pathlib import Path


POLICY = Path("DATA/PROJECT_DATA_TRUST_POLICY.md")


class ProjectDataTrustPolicyTests(unittest.TestCase):
    def test_policy_defines_required_forward_states(self):
        text = POLICY.read_text(encoding="utf-8")
        required = {
            "FORWARD_PIT_CERTIFIABLE",
            "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
            "FORWARD_PIT_NOT_CAPABLE",
            "PAID_ONLY_OR_EXTERNAL_DEPENDENCY",
            "NOT_REQUIRED",
        }
        self.assertTrue(required <= set(text.replace("`", "").split()))

    def test_policy_requires_certification_before_historical_relaxation(self):
        text = POLICY.read_text(encoding="utf-8")
        self.assertIn("HISTORICAL_VERIFIED_RECONSTRUCTION", text)
        self.assertIn("FORWARD_ONLY_SHADOW", text)
        self.assertIn("Only FORWARD_PIT_CERTIFIABLE may unlock historical relaxation.", text)

    def test_policy_allows_bulk_history_only_after_continuous_forward_reproduction(self):
        text = POLICY.read_text(encoding="utf-8")
        self.assertIn("verified continuously reproducible forward chain", text)
        self.assertIn("same-source historical bulk", text)
        self.assertIn("does not relax provenance, available-at treatment, semantic continuity, revision handling", text)

    def test_policy_preserves_free_only_and_2026_outcome_seal(self):
        text = POLICY.read_text(encoding="utf-8").lower()
        self.assertIn("free-only", text)
        self.assertIn("2026 strategy outcomes", text)
        self.assertIn("must not", text)


if __name__ == "__main__":
    unittest.main()
