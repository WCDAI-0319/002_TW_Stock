import unittest

from CODE.monster50.prerequisite_gate import evaluate_prerequisites


class Monster50PrerequisiteGateTests(unittest.TestCase):
    def test_allows_current_rebuilt_generation_without_legacy_d20_fields(self):
        result = evaluate_prerequisites(
            {
                "raw_market_and_benchmark": "PIT_CERTIFIED",
                "dated_industry_membership": "PIT_CERTIFIED",
                "monthly_revenue_asof": "PIT_CERTIFIED",
                "corporate_action_price_convention": "PIT_CERTIFIED",
                "fresh_select_entry_generator": "RESOLVED",
            }
        )

        self.assertEqual("READY", result["status"])
        self.assertEqual("ELIGIBLE", result["formal_scanner"])
        self.assertEqual([], result["blocking_requirements"])

    def test_does_not_require_revenue_when_current_entry_policy_blocks_revenue_filters(self):
        result = evaluate_prerequisites(
            {
                "raw_market_and_benchmark": "PIT_CERTIFIED",
                "dated_industry_membership": "PIT_CERTIFIED",
                "corporate_action_price_convention": "PIT_CERTIFIED",
                "fresh_select_entry_generator": "RESOLVED",
            }
        )

        self.assertEqual("READY", result["status"])
        self.assertEqual([], result["blocking_requirements"])

    def test_reports_only_missing_current_dependencies(self):
        result = evaluate_prerequisites(
            {
                "raw_market_and_benchmark": "PIT_CERTIFIED",
                "dated_industry_membership": "PIT_AMBER",
                "monthly_revenue_asof": "PIT_CERTIFIED",
                "corporate_action_price_convention": "PIT_UNVERIFIED",
                "fresh_select_entry_generator": "UNRESOLVED",
                "semiconductor_type1_taxonomy": "SOURCE_MISSING",
                "industry_multiplier_ledger": "SOURCE_MISSING",
            }
        )

        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(
            [
                "dated_industry_membership",
                "corporate_action_price_convention",
                "fresh_select_entry_generator",
            ],
            result["blocking_requirements"],
        )

    def test_blocks_formal_scanner_when_a_current_source_is_not_certified(self):
        result = evaluate_prerequisites(
            {
                "raw_market_and_benchmark": "PIT_CERTIFIED",
                "dated_industry_membership": "PIT_AMBER",
                "monthly_revenue_asof": "PIT_CERTIFIED",
                "corporate_action_price_convention": "PIT_CERTIFIED",
                "fresh_select_entry_generator": "RESOLVED",
            }
        )

        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual("BLOCKED", result["formal_scanner"])
        self.assertEqual(
            [
                "dated_industry_membership",
            ],
            result["blocking_requirements"],
        )

    def test_includes_manifest_identity_in_gate_result(self):
        result = evaluate_prerequisites(
            {
                "raw_market_and_benchmark": "PIT_CERTIFIED",
                "dated_industry_membership": "PIT_CERTIFIED",
                "monthly_revenue_asof": "PIT_CERTIFIED",
                "corporate_action_price_convention": "PIT_CERTIFIED",
                "fresh_select_entry_generator": "RESOLVED",
            }
        )

        self.assertEqual("READY", result["status"])
        self.assertEqual("ELIGIBLE", result["formal_scanner"])
        self.assertEqual([], result["blocking_requirements"])
        self.assertEqual("MONSTER50-CURRENT-REBUILT-DEPENDENCIES-V1", result["manifest_id"])


if __name__ == "__main__":
    unittest.main()
