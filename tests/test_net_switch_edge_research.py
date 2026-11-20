import unittest

from CODE.job5.net_switch_edge_research import (
    Pair, choose_swaps, expected_edge, switch_targets, SignalBook,
)


class NetSwitchTest(unittest.TestCase):
    def test_expected_net_edge_uses_two_sides(self):
        self.assertAlmostEqual(expected_edge(.025, .010), .008)
        self.assertAlmostEqual(expected_edge(.010, .010), -.007)

    def test_same_state_controls_match_nominal_quota_without_using_direction_to_rank(self):
        pairs = [Pair("A","X",.049,-.001,0), Pair("B","Y",.05,.014,1), Pair("C","Z",.08,.001,2)]
        chosen, native = choose_swaps(pairs,.06)
        self.assertEqual(chosen,{"B"})
        self.assertEqual(native,{"A"})

    def test_preserve_target_exposure_and_unpaired_cash_entry(self):
        targets = {"A":.05,"X":0.,"E":.03}
        changed = switch_targets(targets,[Pair("A","X",.05,-.001,0)],set())
        self.assertEqual(changed,{"A":0.,"X":.05})
        self.assertAlmostEqual(sum(changed.get(k,v) for k,v in targets.items()),sum(targets.values()))

    def test_development_snapshot_and_historical_lock_are_separate(self):
        model=SignalBook({"walk_forward":{"2021-12-29":{"available_through":"2021-12-29","means":{"5:1":.010}}},
                          "locked":{"available_through":"2021-12-30","means":{"5:1":.020}}})
        self.assertIsNone(model.expected("2021-12-28",.99,True))
        self.assertEqual(model.expected("2021-12-29",.99,True),.010)
        self.assertEqual(model.expected("2025-12-29",.99,True),.020)
        self.assertIsNone(model.expected("2024-01-02",None,True))


if __name__=="__main__":
    unittest.main()
