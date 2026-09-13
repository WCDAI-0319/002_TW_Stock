import unittest

from CODE.tw_g.red_event_registry import build_drawdown_events, build_forward_labels


class RedEventRegistryTest(unittest.TestCase):
    def test_double_dip_is_one_episode(self):
        closes = [100, 101, 95, 89, 92, 80, 91, 101]
        events = build_drawdown_events(list(range(len(closes))), closes)
        self.assertEqual(len(events), 1)
        self.assertAlmostEqual(events[0]["max_drawdown"], 1 - 80 / 101)

    def test_forward_labels_do_not_use_anchor_close_as_future(self):
        labels = build_forward_labels(list(range(4)), [100, 90, 80, 120], horizons=(2,))
        self.assertAlmostEqual(labels.loc[0, "forward_max_drawdown_2"], -0.20)


if __name__ == "__main__":
    unittest.main()
