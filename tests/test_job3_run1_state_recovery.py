import unittest

import pandas as pd

from CODE.research.build_job3_run1_state_ledger import apply_d69_permission, attach_run_one_states


class RunOneStateRecoveryTests(unittest.TestCase):
    def test_recovered_weak_state_counts_only_prior_same_code_sessions(self):
        base = pd.DataFrame(
            {
                "lane": ["MONSTER50", "MONSTER50", "MONSTER50", "MONSTER50"],
                "tier": ["CORE"] * 4,
                "selector_id": ["X"] * 4,
                "signal_date": ["2019-01-02", "2019-01-03", "2019-01-04", "2019-01-07"],
                "code": ["1234", "1234", "1234", "9999"],
                "entry_date": ["2019-01-03", "2019-01-04", "2019-01-07", "2019-01-08"],
                "exit_date": ["2019-01-10"] * 4,
            }
        )
        states = base.iloc[:3].copy()
        states["entry_tier"] = ["WEAK_IGNITION", "WEAK_IGNITION", "STRONG_IGNITION"]
        sessions = pd.DatetimeIndex(pd.to_datetime(["2019-01-02", "2019-01-03", "2019-01-04", "2019-01-07"]))

        output = attach_run_one_states(base, states, sessions)

        self.assertEqual(output.run_one_state.tolist(), ["WEAK_IGNITION", "WEAK_IGNITION", "STRONG_IGNITION", "OTHER_UNMAPPED"])
        self.assertEqual(output.prior_same_code_state_10_sessions.tolist(), [0, 1, 0, 0])
        self.assertFalse(output.d69_block.iloc[2])

    def test_d69_permission_removes_only_recovered_blocked_rows(self):
        rows = pd.DataFrame({"d69_block": [False, True, False], "code": ["1", "2", "3"]})

        output = apply_d69_permission(rows)

        self.assertEqual(output.code.tolist(), ["1", "3"])


if __name__ == "__main__":
    unittest.main()
