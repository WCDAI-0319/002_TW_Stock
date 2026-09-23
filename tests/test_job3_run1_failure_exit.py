import unittest

import pandas as pd

from CODE.research.build_job3_run1_failure_exit import build


class RunOneFailureExitTests(unittest.TestCase):
    def test_only_unconfirmed_non_high_precision_row_can_be_released(self):
        base = pd.DataFrame(
            {
                "code": ["0050", "0060"],
                "signal_date": pd.to_datetime(["2025-01-02", "2025-01-02"]),
                "entry_date": pd.to_datetime(["2025-01-03", "2025-01-03"]),
                "exit_date": pd.to_datetime(["2025-01-10", "2025-01-10"]),
                "entry_price": [100.0, 100.0],
                "exit_price": [100.0, 100.0],
                "realized_return": [0.0, 0.0],
                "holding_bd": [5, 5],
                "holding_sessions": [5, 5],
                "exit_reason": ["base", "base"],
                "tier": ["CORE", "HIGH_PRECISION"],
            }
        )
        panel = pd.DataFrame(
            {
                "company_code": ["0050", "0060"],
                "available_at": pd.to_datetime(["2024-12-20", "2024-12-20"]),
                "revenue_month": ["2024-11", "2024-11"],
                "revenue_yoy_pct": [-1.0, 3.0],
                "prior_revenue_yoy_pct": [1.0, 1.0],
                "positive_yoy": [False, True],
                "accelerating_yoy": [False, True],
            }
        )
        market = pd.DataFrame(
            {
                "code": ["0050"] * 4 + ["0060"] * 4,
                "date": pd.to_datetime(["2025-01-03", "2025-01-06", "2025-01-07", "2025-01-08"] * 2),
                "open": [100.0, 95.0, 96.0, 97.0] * 2,
                "high": [101.0, 96.0, 97.0, 98.0] * 2,
                "low": [99.0, 94.0, 95.0, 96.0] * 2,
                "close": [99.0, 95.0, 96.0, 97.0] * 2,
            }
        )
        output, applied = build(base, panel, market, "D62-F1-D1-CLOSE-DOWN-NEXTOPEN", {2025})
        self.assertEqual(applied, 1)
        self.assertEqual(output.loc[0, "exit_date"], pd.Timestamp("2025-01-06"))
        self.assertEqual(output.loc[1, "exit_date"], pd.Timestamp("2025-01-10"))


if __name__ == "__main__":
    unittest.main()
