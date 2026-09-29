import unittest

import pandas as pd

from CODE.research.audit_job45_source_unblock import execution_unit_coverage


class Job45ExecutionUnitCoverageTests(unittest.TestCase):
    def test_numerical_dust_is_not_an_ordinary_lot(self):
        events = pd.DataFrame(
            [{
                "date": pd.Timestamp("2019-03-18"),
                "event_type": "TARGET_DECREASE",
                "code": "3293",
                "price": 100.0,
                "notional": 9.190644e-5,
            }]
        )

        total = execution_unit_coverage(events).set_index("year").loc["ALL"]

        self.assertEqual(1, total.near_zero_numerical_dust_actions)
        self.assertEqual(0, total.integer_inferred_share_actions)
        self.assertEqual(0, total.ordinary_lot_multiple_actions)
        self.assertEqual(0, total.fractional_inferred_share_actions)

    def test_200_shares_is_integer_odd_lot_not_ordinary_lot(self):
        events = pd.DataFrame(
            [{
                "date": pd.Timestamp("2019-01-03"),
                "event_type": "TARGET_INCREASE",
                "code": "6486",
                "price": 50.0,
                "notional": 10_000.0,
            }]
        )

        total = execution_unit_coverage(events).set_index("year").loc["ALL"]

        self.assertEqual(1, total.integer_inferred_share_actions)
        self.assertEqual(1, total.integer_odd_lot_quantity_actions)
        self.assertEqual(0, total.ordinary_lot_multiple_actions)

    def test_1000_shares_is_an_ordinary_lot_multiple(self):
        events = pd.DataFrame(
            [{
                "date": pd.Timestamp("2019-01-03"),
                "event_type": "TARGET_INCREASE",
                "code": "TEST",
                "price": 50.0,
                "notional": 50_000.0,
            }]
        )

        total = execution_unit_coverage(events).set_index("year").loc["ALL"]

        self.assertEqual(1, total.integer_inferred_share_actions)
        self.assertEqual(1, total.ordinary_lot_multiple_actions)
        self.assertEqual(0, total.integer_odd_lot_quantity_actions)


if __name__ == "__main__":
    unittest.main()
