import unittest

import pandas as pd

from CODE.job1.job79r_profit_hold_exit import replay_m50_policy_grid, restore_m50_policy_ids


class Job79rProfitHoldExitTests(unittest.TestCase):
    def test_m50_grid_keeps_independent_next_open_execution_and_policy_identity(self):
        dates = pd.bdate_range("2025-01-02", periods=45)
        market = pd.DataFrame(
            {
                "date": dates, "code": ["2330"] * len(dates),
                "open": [100.0] * len(dates), "high": [101.0] * len(dates),
                "low": [99.0] * len(dates), "close": [100.0] * len(dates),
            }
        )
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["D20"]})

        result = replay_m50_policy_grid(entries, market)

        self.assertEqual({"M50_TERMINAL_40BD", "M50_D44_PROOF_ONLY", "M50_D42_EXIT_ONLY", "M50_D42_D44_COMBINED"}, set(result.policy_id))
        self.assertTrue((result.entry_date == dates[1]).all())
        d44 = result.loc[result.policy_id.eq("M50_D44_PROOF_ONLY")].iloc[0]
        self.assertEqual("D44_PROOF_FAILURE", d44.exit_reason)
        self.assertEqual(dates[12], d44.exit_date)

    def test_m50_grid_rejects_sealed_2026_inputs(self):
        entries = pd.DataFrame({"date": ["2026-01-02"], "code": ["2330"], "entry_tier": ["D20"]})
        market = pd.DataFrame(columns=["date", "code", "open", "high", "low", "close"])

        with self.assertRaisesRegex(ValueError, "2026"):
            replay_m50_policy_grid(entries, market)

    def test_m50_d42_policy_is_omitted_when_next_open_is_not_observable(self):
        dates = pd.bdate_range("2025-01-02", periods=42)
        market = pd.DataFrame(
            {
                "date": dates, "code": ["2330"] * len(dates), "open": [100.0] * len(dates),
                "high": [101.0, 101.0, 116.0] + [101.0] * 38 + [151.0], "low": [99.0] * len(dates),
                "close": [100.0] * len(dates),
            }
        )
        entries = pd.DataFrame({"date": [dates[0]], "code": ["2330"], "entry_tier": ["D20"]})

        result = replay_m50_policy_grid(entries, market)

        self.assertEqual({"M50_TERMINAL_40BD", "M50_D44_PROOF_ONLY"}, set(result.policy_id))

    def test_restores_m50_policy_identity_from_stable_grid_order(self):
        rows = pd.DataFrame(
            {
                "signal_date": ["2025-01-02"] * 4,
                "code": ["2330"] * 4,
                "entry_date": ["2025-01-03"] * 4,
                "exit_reason": ["TERMINAL_40BD", "D42_TERMINAL", "D44_PROOF_PASS_TERMINAL_40BD", "D42_TERMINAL"],
                "policy_id": ["M50_GRID"] * 4,
            }
        )

        result = restore_m50_policy_ids(rows)

        self.assertEqual(
            ["M50_TERMINAL_40BD", "M50_D42_EXIT_ONLY", "M50_D44_PROOF_ONLY", "M50_D42_D44_COMBINED"],
            result.policy_id.tolist(),
        )

    def test_restoration_does_not_mix_nested_m50_tiers(self):
        rows = pd.DataFrame(
            {
                "tier": ["RADAR", "RADAR", "CORE", "CORE"],
                "signal_date": ["2025-01-02"] * 4, "code": ["2330"] * 4,
                "entry_date": ["2025-01-03"] * 4,
                "exit_reason": ["TERMINAL_40BD", "D42_TERMINAL"] * 2,
                "policy_id": ["M50_GRID"] * 4,
            }
        )

        result = restore_m50_policy_ids(rows)

        self.assertEqual(["M50_TERMINAL_40BD", "M50_D42_EXIT_ONLY"] * 2, result.policy_id.tolist())


if __name__ == "__main__":
    unittest.main()
