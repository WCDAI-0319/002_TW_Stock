from datetime import date
from decimal import Decimal as D
from types import SimpleNamespace
import unittest

from CODE.job5.gim_entry_exit_switch import (
    aligned_entry_rows, entry_counts, market_transition, rank_rotation, revenue_supported,
)


class GimDecisionTest(unittest.TestCase):
    def test_missing_cap_does_not_manufacture_transitions(self):
        self.assertEqual(market_transition(.75, None), (False,False))
        self.assertEqual(market_transition(None, 1.), (False,False))
        self.assertEqual(market_transition(.75, 1.), (False,True))
        self.assertEqual(market_transition(.75, .75), (True,False))
        self.assertEqual(market_transition(0., .0), (False,False))

    def test_turn_requires_real_earlier_rank_gain_and_distinct_band(self):
        def row(p):
            return SimpleNamespace(ret20_percentile=p)
        self.assertTrue(rank_rotation(row(.84),row(.77)))
        self.assertFalse(rank_rotation(row(.91),row(.77)))
        self.assertFalse(rank_rotation(row(.84),row(.81)))
        self.assertFalse(rank_rotation(row(.84),None))
        self.assertFalse(rank_rotation(row(.84),row(float("nan"))))

    def test_revenue_same_date_waits(self):
        r=SimpleNamespace(date=date(2021,1,12), revenue_available_at=date(2021,1,12),
                          i_revenue_available=True,i_revenue_confirmed=True)
        self.assertFalse(revenue_supported(r))
        r.revenue_available_at=date(2021,1,11)
        self.assertTrue(revenue_supported(r))
        r.i_revenue_confirmed=False
        self.assertFalse(revenue_supported(r))

    def test_displacement_matches_real_baseline_episodes_only(self):
        day="2021-01-15"
        original=[dict(code="1001", first=day, net=D("552"), unknown=[],nonnegative_gaps=[])]
        candidate=[dict(code="2001", first=day, net=D("-98"), unknown=[],nonnegative_gaps=[])]
        records=[dict(date=day,entry=dict(incoming="2001",incumbent="1001",actual_notional=5000))]
        values=aligned_entry_rows(original,candidate,dict(policy_records=records))
        stats=entry_counts(values)
        self.assertEqual(stats["displaced_baseline_winners"],1)
        self.assertEqual(stats["displaced_baseline_win_net_ntd"],D("552"))
        self.assertEqual(stats["exact_baseline_overlap"],0)
        self.assertEqual(stats["incoming_episode_net_ntd"],D("-98"))


if __name__=="__main__":
    unittest.main()
