import unittest
from CODE.job5.balanced_entry_confirmation_longrun import Watch, reduction_targets, first_entry_target


class EntryConfirmationTests(unittest.TestCase):
    def test_third_distinct_close_and_corporate_unknown(self):
        watch = Watch(0, 10.)
        watch.observe(0, 11.)
        watch.observe(0, 9.)
        watch.observe(1, None)
        watch.observe(2, 9.)
        self.assertIsNone(watch.direction)
        watch.observe(3, 10.)
        self.assertEqual((watch.direction, watch.third), ("nonpositive", 3))
        bad = Watch(0, 10.)
        for day in range(3):
            bad.observe(day, 11., corporate=day == 1)
        self.assertEqual(bad.direction, "unknown")

    def test_reductions_share_same_requested_budget_on_a_common_state(self):
        targets = {"a": .08, "b": .04}
        trim = reduction_targets(targets, {"a": .06, "b": .03}, {"a"}, False)
        neutral = reduction_targets(targets, {"a": .06, "b": .03}, {"a"}, True)
        self.assertAlmostEqual(trim["a"], .03)
        self.assertAlmostEqual(sum(neutral.values()), sum(trim.get(k, v) for k, v in targets.items()))
        self.assertTrue(all(neutral[k] < targets[k] for k in neutral))

    def test_confirmation_expires_and_preserves_a_native_sale(self):
        watch = Watch(10, 10.)
        for i in range(3):
            watch.observe(10+i, 15.)
        self.assertFalse(watch.eligible(12))
        self.assertTrue(watch.eligible(13))
        self.assertFalse(watch.eligible(19))
        self.assertEqual(first_entry_target(watch, 13, .01, .03, False, .5), .01)
        self.assertEqual(first_entry_target(watch, 19, .06, .03, False, .5), .03)

    def test_first_entry_does_not_use_an_execution_close_and_stage_sticks(self):
        watch = Watch(10, 10.)
        self.assertEqual(first_entry_target(watch, 10, .08, 0., False, .5), .04)
        for i in range(3):
            watch.observe(10+i, 9.)
        self.assertEqual(first_entry_target(watch, 12, .08, .03, False, .5), .03)
        self.assertEqual(first_entry_target(watch, 13, .08, .03, False, .5), .03)
        self.assertEqual(first_entry_target(watch, 13, .08, .03, True, .5), .08)
        self.assertEqual(first_entry_target(watch, 13, .08, 0., False, 0.), 0.)


if __name__ == "__main__":
    unittest.main()
