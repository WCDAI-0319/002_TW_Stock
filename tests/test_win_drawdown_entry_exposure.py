import unittest
from CODE.job5.win_drawdown_entry_exposure import (
    RiskState, evaluate_gate, exact_tags, fast_reentry, peak_trough,
)


class EntryExposurePolicies(unittest.TestCase):
    def test_two_exact_reasons_independent_of_native_order(self):
        a="MOMENTUM_STRENGTH_ADD"
        b="RANK_PROMOTION_ADD"
        self.assertTrue(exact_tags(a+"|"+b))
        self.assertTrue(exact_tags(b+"|"+a))
        self.assertFalse(exact_tags(a))
        self.assertFalse(exact_tags(a+"|"+b+"|CAPITAL_RELEASE_ADD"))
        self.assertFalse(exact_tags(a+"|"+b+"_LATE"))

    def test_reentry_is_one_or_two_completed_session_steps(self):
        self.assertFalse(fast_reentry(12,None))
        self.assertFalse(fast_reentry(12,12))
        self.assertFalse(fast_reentry(12,13))
        self.assertTrue(fast_reentry(12,11))
        self.assertTrue(fast_reentry(12,10))
        self.assertFalse(fast_reentry(12,9))

    def test_exposure_restores_after_third_positive_stable_close(self):
        s=RiskState()
        self.assertEqual([s.update(v) for v in (1.,.75,.75,.75,.75)], [False,True,True,True,False])
        self.assertEqual([s.update(v) for v in (.5,.75)], [True,False])

    def test_red_and_unknown_inherit_native_no_extra_cap(self):
        s=RiskState()
        self.assertEqual([s.update(v) for v in (1.,0.,0.,0.,.5,None,.5)], [False,False,False,False,True,False,False])

    def test_drawdown_includes_reference_peak_in_later_window(self):
        data=[dict(date="prior",nav=100.),dict(date="first",nav=90.),
              dict(date="bottom",nav=80.),dict(date="last",nav=110.)]
        d=peak_trough(data)
        self.assertEqual((d["peak"],d["trough"]),("prior","bottom"))
        self.assertAlmostEqual(d["mdd"],-.2)

    def test_research_gate_requires_both_windows_and_exact_win_ratio(self):
        def account(wins,total,mdd):
            return dict(episodes=dict(wins=wins,completed=total,lower=wins/total),path=dict(mdd=mdd,cagr=.30))
        ref={w:account(1312,2690,-.4) for w in ("full","verification")}
        candidate={"full":account(1313,2690,-.35),"verification":account(1311,2688,-.37)}
        gates=evaluate_gate(candidate,ref)
        self.assertTrue(gates["full"]["win_higher"])
        self.assertFalse(gates["verification"]["win_higher"])
        self.assertFalse(gates["passes_both_windows"])


if __name__=="__main__":
    unittest.main()
