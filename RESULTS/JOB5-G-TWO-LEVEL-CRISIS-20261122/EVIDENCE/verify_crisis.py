"""Focused checks for crisis sequencing, open-only sizing and settled funding."""
import unittest
from math import isclose

from analyse_events import FEE, SEED, replay, target_trade
from replay_crisis import Crisis
from replay_strict import strict_caps


class RuleChecks(unittest.TestCase):
    def test_only_crisis_arms_and_release_is_one_step(self):
        mode=Crisis()
        cases=[("GREEN",1),("YELLOW",.8),("ORANGE",.5),("YELLOW",.8),
               ("YELLOW",.8),("GREEN",1),("YELLOW",.8)]
        rows=[mode.step(*case) for case in cases]
        self.assertEqual([r["transition"] for r in rows],
                         ["HOLD","HOLD","ARM","HOLD","HOLD","RELEASE","HOLD"])
        self.assertEqual([r["binary_target"] for r in rows],[1,.8,.5,.5,.5,1,.8])

    def test_gap_red_and_falling_cap_reset_recovery(self):
        mode=Crisis()
        rows=[mode.step(*case) for case in [
            ("ORANGE",.5),("GREEN",1),("YELLOW",.8),("NA",None),("RED",0),
            ("GREEN",1),("GREEN",1),("GREEN",1)]]
        self.assertEqual([r["binary_target"] for r in rows],[.5,.5,.5,None,0,.5,.5,1])
        self.assertEqual([r["calm_closes"] for r in rows],[0,1,0,0,0,1,2,3])

    def test_strict_normal_green_yellow_and_red_guard(self):
        inputs=[("GREEN",1),("YELLOW",.8),("GREEN",1),("ORANGE",.5),("YELLOW",.8),
                ("RED",0),("NA",None),("YELLOW",.8),("GREEN",1),("GREEN",1),("GREEN",1)]
        raw=[dict(decision_date=f"2020-01-{i+1:02d}",g_state=lamp,current_cap=cap)
             for i,(lamp,cap) in enumerate(inputs)]
        rows=list(strict_caps(raw))
        self.assertEqual([r["strict_cap"] for r in rows],[1,1,1,.5,.5,0,0,.5,.5,.5,1])
        self.assertEqual([r["control_cap"] for r in rows],[1,1,1,1,1,0,0,1,1,1,1])

    def test_sell_fee_is_in_target_and_unsettled_sale_cannot_refill(self):
        stock=SEED
        trade,intent=target_trade(stock,SEED,.5,0)
        self.assertEqual(trade,intent)
        self.assertTrue(isclose((stock+trade)/(SEED+trade*FEE),.5,abs_tol=1e-14))
        days=["2026-01-05","2026-01-06","2026-01-07"]
        px={day:dict(open=100,close=100,volume=10000) for day in days}
        px["preclose"]=100
        orders={d:dict(target=(.5 if n==0 else 1.0),signal="fixture",intent="fixture")
                for n,d in enumerate(days)}
        maturity={days[0]:days[-1],days[-1]:"2026-01-09"}
        a,b,c=replay(days,px,maturity,{},1.0,orders)
        self.assertGreater(a["t2_sale_receivables"],0)
        self.assertGreater(b["intended_gross"],0)
        self.assertEqual(b["actual_gross"],0)
        self.assertGreater(c["actual_gross"],0)
        self.assertEqual(c["t2_sale_receivables"],0)
        self.assertTrue(isclose(c["post_open_stock_fraction"],1.0,abs_tol=1e-14))

if __name__=="__main__":
    unittest.main()
