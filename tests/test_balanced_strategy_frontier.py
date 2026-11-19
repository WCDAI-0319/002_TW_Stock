import unittest
from types import SimpleNamespace

from CODE.job5.balanced_strategy_frontier import allow_entry, allow_winner_add, unbooked_preview


class FrontierTest(unittest.TestCase):
    def test_risk_limited_entry_uses_observed_rank_only(self):
        self.assertFalse(allow_entry(.75, .949))
        self.assertTrue(allow_entry(.75, .95))
        self.assertTrue(allow_entry(.75, .82, .80))
        self.assertTrue(allow_entry(.75, None))
        self.assertTrue(allow_entry(1., .2))

    def test_winner_add_permits_observed_reconfirmation(self):
        self.assertFalse(allow_winner_add(11., 10., False))
        self.assertTrue(allow_winner_add(11., 10., True))
        self.assertTrue(allow_winner_add(9., 10., False))
        self.assertTrue(allow_winner_add(None, 10., False))

    def test_t2_preview_rolls_back_reservations_on_success_and_failure(self):
        funding = SimpleNamespace(remaining=100, orders=["existing"])

        def rebalance(fail):
            funding.remaining-=10
            funding.orders.append("trial")
            if fail:
                raise ValueError("native capacity rejection")
            return funding.remaining

        self.assertEqual(unbooked_preview(rebalance,funding,False),90)
        self.assertEqual((funding.remaining,funding.orders),(100,["existing"]))
        with self.assertRaisesRegex(ValueError,"native capacity"):
            unbooked_preview(rebalance,funding,True)
        self.assertEqual((funding.remaining,funding.orders),(100,["existing"]))
