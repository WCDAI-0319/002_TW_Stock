import unittest

from CODE.job5.drawdown_entry_ranking import better_pair, gates


class DrawdownRankingTests(unittest.TestCase):
    def test_single_slot_weight_follows_selected_donor(self):
        scores=dict(a=dict(score=.16),b=dict(score=.20),c=dict(score=.24),d=dict(score=.25))
        move=better_pair([("a",.11,"MAIN"),("b",.07,"ACTIVATION")],
                         [("c","MAIN"),("d","ACTIVATION")],scores)
        self.assertEqual(move[1:],("a","c",.11,"MAIN"))

    def test_unknown_and_incompatible_candidates_leave_native_choice(self):
        scores=dict(a=dict(score=.16),b=dict(score=.200))
        self.assertIsNone(better_pair([("a",.11,"MAIN")],[("b","ACTIVATION")],scores))
        self.assertIsNone(better_pair([("a",.11,"MAIN")],[("c","MAIN")],scores))
        self.assertIsNone(better_pair([("no_source",.11,"MAIN")],[("b","MAIN")],scores))

    def test_gain_floor_and_deterministic_tie_break(self):
        scores=dict(a=dict(score=.16),b=dict(score=.173),c=dict(score=.21),z=dict(score=.21))
        rows=[("a",.07,"MAIN")]
        self.assertIsNone(better_pair(rows,[("b","MAIN")],scores))
        self.assertEqual(better_pair(rows,[("z","MAIN"),("c","MAIN")],scores)[2],"c")

    def test_joint_outcome_needs_both_windows(self):
        def snapshot(wins, episodes, multiple, cagr, mdd):
            return dict(episodes=dict(wins=wins,completed=episodes,lower=wins/episodes),
                        path=dict(terminal_multiple=multiple,cagr=cagr,mdd=mdd),mean_exposure_nav=.65)
        old={key:snapshot(100,200,2.,.19,-.30) for key in ("full","verification")}
        trial={key:snapshot(101,200,2.1,.20,-.30) for key in old}
        self.assertTrue(gates(trial,old)["passes_both"])
        trial["verification"]=snapshot(100,201,2.1,.20,-.25)
        self.assertFalse(gates(trial,old)["passes_both"])


if __name__=="__main__":
    unittest.main()
