import unittest

import pandas as pd

from CODE.research.reconcile_job45_dsm_cash import reconcile


class CashReconciliationTests(unittest.TestCase):
    def test_nominal_buckets_are_bounded_by_actual_cash(self):
        nav = pd.DataFrame({
            "date": ["2025-01-02", "2025-01-03"],
            "cash_close": [80.0, 80.0],
            "nav_close": [100.0, 100.0],
            "g_required_cash": [100.0, 30.0],
            "opportunity_required_cash": [20.0, 20.0],
            "avoidable_idle_cash": [0.0, 30.0],
        })
        result = reconcile(nav)
        self.assertEqual(result.g_required_cash_reconciled.tolist(), [80.0, 30.0])
        self.assertEqual(result.opportunity_required_cash_reconciled.tolist(), [0.0, 20.0])
        self.assertEqual(result.avoidable_idle_cash_reconciled.tolist(), [0.0, 30.0])
        self.assertEqual(result.reconciliation_error.max(), 0.0)


if __name__ == "__main__":
    unittest.main()
