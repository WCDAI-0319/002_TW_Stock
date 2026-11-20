from decimal import Decimal as D
import unittest

from CODE.job5.exit_recovery_bound import (
    CAUSE, episode_metrics, evaluate_episode, liquidation_net, paired_exits, should_exit, summarize_bound,
)


class EarlierExitTest(unittest.TestCase):
    def setUp(self):
        self.base = dict(code="1234", first="2021-01-04", last="2021-01-08", net=D("-1"))
        self.market = {
            ("2021-01-04", "1234"): (None, D("10"), None),
            ("2021-01-05", "1234"): (D("12"), D("10"), D("100")),
            ("2021-01-06", "1234"): (D("13"), D("12"), D("6")),
            ("2021-01-08", "1234"): (D("20"), None, None),
        }
        self.due = {"2021-01-05": "2021-01-07", "2021-01-06":"2021-01-08"}

    def snapshot(self, date, signal, net, qty, complex_rights=False):
        return dict(day=date, decision=signal, net=D(net), quantity=D(qty), complex_rights=complex_rights)

    def test_retains_partial_trade_cash_and_quantity_and_counts_once(self):
        earlier = self.snapshot("2021-01-05", "2021-01-04", "-100.35", "10")
        after_partial = self.snapshot("2021-01-06", "2021-01-05", "-81", "8")
        row = dict(self.base, snapshots=[earlier, after_partial])
        result = evaluate_episode(row, self.market, self.due)
        self.assertEqual(result["first_positive"]["net"], D("19.2300"))
        self.assertEqual(result["best_open"]["net"], D("22.6360"))
        self.assertEqual(result["first_positive"]["due"], "2021-01-07")
        self.assertTrue(result["volume_supported_flip"])
        counts = summarize_bound([dict(result, original_status="loser")])
        self.assertEqual((counts["lower"], counts["upper"]), (1, 1))

    def test_never_uses_entry_or_original_exit_day(self):
        row = dict(self.base, snapshots=[
            self.snapshot("2021-01-04", "2020-12-31", "0", "12"),
            self.snapshot("2021-01-08", "2021-01-07", "-100", "10"),
        ])
        result = evaluate_episode(row, self.market, self.due)
        self.assertEqual(result["status"], "never_flipped")
        self.assertIsNone(result["best_open"])

    def test_unresolved_right_and_open_only_count_toward_upper(self):
        row = dict(self.base, snapshots=[
            self.snapshot("2021-01-05", "2021-01-04", "-100", "10", complex_rights=True),
            self.snapshot("2021-01-07", "2021-01-06", "-100", "10"),
        ])
        result = evaluate_episode(row, self.market, self.due)
        self.assertEqual(result["unresolved"], {"corporate_rights": 1, "unresolved_open_source": 1})
        counts = summarize_bound([dict(result, original_status="loser")])
        self.assertEqual((counts["lower"], counts["upper"]), (0, 1))

    def test_fee_and_signal_edges(self):
        self.assertLess(liquidation_net(D("-100.35"), D("10"), D("10.05")), D("0"))
        self.assertTrue(should_exit(5, .006, .018))
        self.assertFalse(should_exit(6, .006, .018))
        self.assertFalse(should_exit(3, .004, .018))
        self.assertFalse(should_exit(3, .006, .012))

    def test_closed_episode_fees_sum_actual_fills(self):
        row = dict(self.base, unknown=[], nonnegative_gaps=[],
                   actions=[dict(fees="0.35"), dict(fees="0.42")])
        summary = episode_metrics([row])
        self.assertEqual(summary["completed_episode_fees_ntd"], D("0.77"))
        self.assertEqual((summary["wins"], summary["losses"]), (0, 1))
        self.assertEqual(episode_metrics([])["upper"], None)

    def test_pair_at_most_once_and_requires_original_overlap(self):
        old = dict(self.base, unknown=[], nonnegative_gaps=[])
        later_old = dict(old, first="2021-01-08", last="2021-01-12")
        first = dict(old, first="2021-01-05", last="2021-01-06",
                     actions=[dict(routing_cause=CAUSE, notional=100)], net=D("2"))
        second = dict(first, first="2021-01-06", last="2021-01-07")
        offsets = {date:i for i, date in enumerate(
            ("2021-01-04","2021-01-05","2021-01-06","2021-01-07","2021-01-08","2021-01-12"))}
        pairs, missing = paired_exits([old, later_old], [first, second], offsets, 3)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(len(missing), 1)
        self.assertEqual(pairs[0]["original_first"], "2021-01-04")


if __name__ == "__main__":
    unittest.main()
