from fractions import Fraction
import unittest
from CODE.job5.high_win_exit_gate import (
    MODES, RULE, can_pause, choose_mode, full_precision_gate, last_change, strength,
)


class ExitGateTest(unittest.TestCase):
    def test_only_persistent_eligible_momentum(self):
        strong=[(.93,True,True),(.91,True,True),(.96,True,True)]
        self.assertTrue(strength(strong))
        self.assertFalse(strength([(.89,True,True),*strong[1:]]))
        self.assertFalse(strength([*strong[:-1],(.96,False,True)]))
        self.assertIsNone(strength([*strong[:-1],(.96,True,False)]))
        self.assertIsNone(strength([None,*strong[1:]]))
        self.assertIsNone(strength(strong[1:]))

    def test_missing_observations_keep_exit_on(self):
        for mode in MODES:
            self.assertFalse(can_pause(dict(g_support=None,persistent_strength=True),mode))
            self.assertFalse(can_pause(dict(g_support=True,persistent_strength=None),mode))
        facts=dict(g_support=False,persistent_strength=True)
        self.assertFalse(can_pause(facts,MODES[0]))
        self.assertTrue(can_pause(facts,MODES[1]))

    def test_fallback_uses_coverage_without_outcome_labels(self):
        n=RULE["minimum_development_sales"]
        rows=[dict(decision=f"{2019+i%3}-03-01",code=str(i),persistent_strength=True,
                   g_support=(i<n-1)) for i in range(n)]
        self.assertEqual(choose_mode(rows),MODES[1])
        rows[-1]["g_support"]=True
        self.assertEqual(choose_mode(rows),MODES[0])

    def test_changes_do_not_bridge_unknown_observations(self):
        self.assertEqual(last_change([1,.75,None,1]),dict(direction="down",sessions_ago=2))
        self.assertIsNone(last_change([.75,None,1]))

    def test_comparison_uses_exact_episode_fractions(self):
        def path(multiple,wins,completed):
            return dict(path=dict(terminal_multiple=multiple),episodes=dict(wins=wins,completed=completed))
        baseline=path(21.46,1312,2690)
        lower=path(21.47,1311,2688)
        self.assertLess(Fraction(1311,2688),Fraction(1312,2690))
        self.assertEqual(full_precision_gate(lower,baseline),dict(cagr_higher=True,win_not_lower=False))
        self.assertEqual(full_precision_gate(baseline,baseline),dict(cagr_higher=False,win_not_lower=True))


if __name__=="__main__":
    unittest.main()
