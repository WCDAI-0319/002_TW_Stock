import unittest

import pandas as pd

from CODE.research.build_job3_run1_integrated_r6 import combine_r3_r4_r5


def _row(code: str, exit_date: str, reason: str = "FROZEN") -> dict[str, object]:
    return {
        "lane": "MONSTER50",
        "tier": "CORE",
        "selector_id": "S",
        "signal_date": "2020-01-01",
        "code": code,
        "entry_date": "2020-01-02",
        "entry_price": 10.0,
        "policy_id": "P",
        "exit_date": exit_date,
        "exit_price": 9.0,
        "exit_reason": reason,
        "holding_sessions": 5,
        "realized_return": -0.1,
        "yearly_reset_eligibility_exit_date": "2020-01-10",
    }


class IntegratedR6Tests(unittest.TestCase):
    def test_combines_earlier_r5_exit_and_removes_only_r4_blocked_identity(self):
        r3 = pd.DataFrame([_row("1", "2020-01-10", "R3"), _row("2", "2020-01-10", "R3")])
        state = r3.drop(columns=["yearly_reset_eligibility_exit_date"]).copy()
        state["d69_block"] = [False, True]
        r5 = state.copy()
        r5["d72_d3_exit_applied"] = [True, False]
        r5.loc[0, ["exit_date", "exit_price", "exit_reason", "holding_sessions", "realized_return"]] = [
            "2020-01-06", 8.0, "R5", 3, -0.2
        ]

        result, summary = combine_r3_r4_r5(r3, state, r5, apply_r4=True, apply_r5=True)

        self.assertEqual(result.code.tolist(), ["1"])
        self.assertEqual(result.exit_reason.tolist(), ["R5"])
        self.assertEqual(result.yearly_reset_eligibility_exit_date.tolist(), ["2020-01-10"])
        self.assertEqual(summary["r4_removed"], 1)
        self.assertEqual(summary["r5_earlier_exit_applied"], 1)

    def test_rejects_misaligned_carrier_rows(self):
        r3 = pd.DataFrame([_row("1", "2020-01-10")])
        state = r3.drop(columns=["yearly_reset_eligibility_exit_date"]).copy()
        state.loc[0, "code"] = "9"
        state["d69_block"] = False
        r5 = state.copy()
        r5["d72_d3_exit_applied"] = False

        with self.assertRaisesRegex(ValueError, "identity alignment"):
            combine_r3_r4_r5(r3, state, r5, apply_r4=False, apply_r5=False)


if __name__ == "__main__":
    unittest.main()
