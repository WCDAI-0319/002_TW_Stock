import unittest

from CODE.monster50.prerequisite_gate import evaluate_prerequisites


class Monster50PrerequisiteGateTests(unittest.TestCase):
    def test_blocks_formal_scanner_when_any_required_source_is_not_certified(self):
        result = evaluate_prerequisites(
            {
                "historical_industry_membership": "PIT_AMBER",
                "semiconductor_type1_taxonomy": "SOURCE_MISSING",
                "industry_multiplier_ledger": "SOURCE_MISSING",
                "monthly_revenue_vintage": "PIT_AMBER",
                "corporate_action_truth": "PIT_UNVERIFIED",
            }
        )

        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual("BLOCKED", result["formal_scanner"])
        self.assertEqual(
            [
                "historical_industry_membership",
                "semiconductor_type1_taxonomy",
                "industry_multiplier_ledger",
                "corporate_action_truth",
            ],
            result["blocking_requirements"],
        )

    def test_allows_formal_scanner_only_when_required_sources_are_certified(self):
        result = evaluate_prerequisites(
            {
                "historical_industry_membership": "PIT_CERTIFIED",
                "semiconductor_type1_taxonomy": "PIT_CERTIFIED",
                "industry_multiplier_ledger": "PIT_CERTIFIED",
                "monthly_revenue_vintage": "PIT_AMBER",
                "corporate_action_truth": "PIT_CERTIFIED",
            }
        )

        self.assertEqual("READY", result["status"])
        self.assertEqual("ELIGIBLE", result["formal_scanner"])
        self.assertEqual([], result["blocking_requirements"])


if __name__ == "__main__":
    unittest.main()
