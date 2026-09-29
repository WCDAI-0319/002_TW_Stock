import pandas as pd
import unittest

from CODE.research.run_job4_target_weight_portfolio import select_strict_cap_first_orders


def book(values, target, mandatory=()):
    return pd.DataFrame({
        "code": [f"{i:04d}" for i in range(len(values))],
        "current_notional": values,
        "target_notional": target,
        "delta_notional": [after - before for before, after in zip(values, target)],
        "tradable": True,
        "valid": True,
        "score": 1.0,
        "mandatory_exit": [i in mandatory for i in range(len(values))],
    })


def route(targets, cap, budget):
    return select_strict_cap_first_orders(
        targets, nav=150.0, gross_before=sum(targets.current_notional),
        g_cap=cap, locked_cap_excess=0.0, action_budget=budget,
        no_trade_band_bps=0.0, priority_mode="EXACT",
        replacement_advantage_ratio=0.0, prior_at_cap=False,
    )


class CapFirstTests(unittest.TestCase):
    def test_three_holdings_two_orders_can_satisfy_exposure_cap(self):
        orders = route(book([50.0] * 3, [16.0] * 3), cap=1 / 3, budget=2)
        self.assertEqual(len(orders), 2)
        self.assertLessEqual(sum(orders.delta_notional), -100 + 1e-7)
        self.assertTrue(all(orders.delta_notional < 0))

    def test_zero_g_with_more_positions_than_actions_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "maximum reducible inventory"):
            route(book([10.0] * 3, [0.0] * 3), cap=0.0, budget=2)

    def test_mandatory_lifecycle_exits_are_never_deferred(self):
        with self.assertRaisesRegex(ValueError, "mandatory lifecycle actions"):
            route(book([10.0] * 3, [0.0] * 3, mandatory=(0, 1, 2)), cap=0.0, budget=2)


if __name__ == "__main__":
    unittest.main()
