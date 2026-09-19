import unittest

import pandas as pd


class BlockBCausalStackingTests(unittest.TestCase):
    def test_overlay_uses_only_pre_outcome_m50_anchor_and_preserves_frozen_return(self):
        from CODE.research.evaluate_job2_block_b_causal_stacking import causal_m50_anchor_overlay

        stacks = pd.DataFrame([{"code": "1234", "m50_signal_date": "2020-01-02", "stack_signal_date": "2020-01-03", "configuration_id": "C"}])
        trades = pd.DataFrame([
            {"code": "1234", "signal_date": "2020-01-02", "lane": "MONSTER50", "tier": "RADAR", "realized_return": 0.2},
            {"code": "1234", "signal_date": "2020-01-03", "lane": "MONSTER50", "tier": "RADAR", "realized_return": 0.9},
        ])

        actual = causal_m50_anchor_overlay(stacks, trades, m50_tier="RADAR")

        self.assertEqual(1, len(actual))
        self.assertEqual(0.2, actual["realized_return"].iloc[0])
        self.assertEqual("2020-01-03", actual["stack_signal_date"].iloc[0].strftime("%Y-%m-%d"))


if __name__ == "__main__":
    unittest.main()
