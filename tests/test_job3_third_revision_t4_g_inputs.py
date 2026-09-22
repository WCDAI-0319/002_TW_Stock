import unittest

import pandas as pd

from CODE.research.build_job3_third_revision_t4_g_inputs import apply_cap_map, attach_counterfactual_g


class T4GInputTests(unittest.TestCase):
    def test_global_cap_map_changes_only_cap_and_preserves_state_history(self):
        ledger = pd.DataFrame({"decision_date": ["2020-01-02", "2020-01-03"], "g_state": ["GREEN", "ORANGE"], "current_cap": [1.0, 0.5]})
        actual = apply_cap_map(ledger, {"GREEN": 1.0, "YELLOW": 0.85, "ORANGE": 0.60, "RED": 0.0})
        self.assertEqual(["GREEN", "ORANGE"], actual.g_state.tolist())
        self.assertEqual([1.0, 0.60], actual.current_cap.tolist())

    def test_global_cap_map_requires_each_canonical_state(self):
        ledger = pd.DataFrame({"g_state": ["GREEN"], "current_cap": [1.0]})
        with self.assertRaises(ValueError):
            apply_cap_map(ledger, {"GREEN": 1.0, "YELLOW": 0.8})

    def test_warmup_unavailable_rows_remain_fail_closed(self):
        ledger = pd.DataFrame({"g_state": [None, "GREEN"], "current_cap": [float("nan"), 1.0]})
        actual = apply_cap_map(ledger, {"GREEN": 1.0, "YELLOW": 0.85, "ORANGE": 0.60, "RED": 0.0})
        self.assertTrue(pd.isna(actual.loc[0, "g_state"]))
        self.assertEqual(0.0, actual.loc[0, "current_cap"])

    def test_counterfactual_g_replaces_carrier_cap_and_scales_only_mechanical_fractions(self):
        trades = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-02"]), "decision_date": pd.to_datetime(["2020-01-02"]), "current_cap": [0.5], "allocation_fraction": [0.2], "sized_allocation_fraction": [0.1]})
        ledger = pd.DataFrame({"decision_date": pd.to_datetime(["2020-01-02"]), "g_state": ["ORANGE"], "current_cap": [0.6]})
        actual = attach_counterfactual_g(trades, ledger)
        self.assertEqual(0.6, actual.loc[0, "current_cap"])
        self.assertAlmostEqual(0.24, actual.loc[0, "allocation_fraction"])
        self.assertAlmostEqual(0.12, actual.loc[0, "sized_allocation_fraction"])
        self.assertEqual(pd.Timestamp("2020-01-02"), actual.loc[0, "decision_date"])


if __name__ == "__main__":
    unittest.main()
