import unittest
import numpy as np
import pandas as pd
from CODE.research.job4_capital_auction import auction_targets, AuctionInfeasible


def rows(scores, weights=None, legal=None, tradable=None):
    n=len(scores)
    return pd.DataFrame({'code':[f'{i+1000}' for i in range(n)],'final_score':scores,
                         'current_weight':weights or [0.]*n,'legal':legal or [True]*n,
                         'tradable':tradable or [True]*n})


class CapitalAuctionTests(unittest.TestCase):
    def solve(self, frame, cap=1., **params):
        return auction_targets(frame,cap=cap,score_definition='fixture-v1',**params)

    def test_cash_can_win_and_no_minimum_k(self):
        result=self.solve(rows([.9,1.,.4]))
        self.assertEqual(result['K'],0)
        self.assertEqual(result['cash_weight'],1.)

    def test_budget_and_positive_full_vector(self):
        result=self.solve(rows([3.,2.5,2.]),cap=.75)
        np.testing.assert_allclose(result['targets'].target_weight,[.75*2/4.5,.75*1.5/4.5,.75/4.5])
        self.assertAlmostEqual(result['cash_weight'],.25)
        self.assertEqual(result['K'],3)

    def test_weak_quality_keeps_cash_independent_of_candidate_count(self):
        one=self.solve(rows([1.2]))
        many=self.solve(rows([1.2]*10))
        self.assertAlmostEqual(one['stock_weight'],.2)
        self.assertAlmostEqual(many['stock_weight'],.2)

    def test_k_follows_score_distribution(self):
        ordinary=self.solve(rows([2.]*12))
        exceptional=self.solve(rows([50.]+[1.1]*11))
        self.assertEqual(ordinary['K'],12)
        self.assertEqual(exceptional['K'],1)
        self.assertGreater(exceptional['cash_weight'],0.)

    def test_fifteen_is_guard_not_upstream_required_k(self):
        result=self.solve(rows([2.]*30))
        self.assertEqual(result['K'],15)
        self.assertLessEqual(result['stock_weight'],1.)
        self.assertEqual(result['targets'].target_weight.gt(0).sum(),15)

    def test_red_zero_with_clear_exit_and_replacement(self):
        result=self.solve(rows([3.,3.],[.2,.2],[False,True]),cap=0.)
        self.assertEqual(result['K'],0)
        reasons=result['targets'].set_index('code').reason
        self.assertEqual(reasons['1000'],'EXIT')
        self.assertEqual(reasons['1001'],'G_REDUCTION')

    def test_locked_weight_reserves_capacity_and_slots(self):
        result=self.solve(rows([0.,3.,2.],[.4,0.,0.],[False,True,True],[False,True,True]),cap=.75)
        self.assertEqual(result['targets'].iloc[0].target_weight,.4)
        self.assertEqual(result['targets'].iloc[0].reason,'PENDING_EXIT_UNTRADABLE')
        self.assertLessEqual(result['stock_weight'],.75+1e-12)
        with self.assertRaises(AuctionInfeasible):
            self.solve(rows([0.],[.4],[False],[False]),cap=.3)

    def test_multi_name_overtake_and_delta_semantics(self):
        result=self.solve(rows([1.01,1.02,10.,9.],[.5,.5,0.,0.]))
        view=result['targets'].set_index('code')
        self.assertEqual(view.loc['1000','reason'],'REPLACEMENT')
        self.assertEqual(view.loc['1001','reason'],'REPLACEMENT')
        self.assertEqual(view.loc['1002','reason'],'NEW_ENTRY')
        self.assertEqual(view.loc['1003','reason'],'NEW_ENTRY')

    def test_allocation_is_deterministic_and_permutation_invariant(self):
        frame=rows([2.]*20)
        a=self.solve(frame)['targets'].set_index('code').target_weight.sort_index()
        b=self.solve(frame.sample(frac=1,random_state=4))['targets'].set_index('code').target_weight.sort_index()
        pd.testing.assert_series_equal(a,b)

    def test_concentration_is_explicit_and_not_extra_score_reward(self):
        frame=rows([5.,3.,2.])
        broad=self.solve(frame,concentration_power=1.)
        narrow=self.solve(frame,concentration_power=4.)
        self.assertGreater(narrow['targets'].iloc[0].target_weight,broad['targets'].iloc[0].target_weight)
        pd.testing.assert_series_equal(narrow['targets'].final_score,frame.final_score)

    def test_invalid_actual_state_scores_and_unbound_definition_fail(self):
        cases=[rows([2.,np.nan]),rows([2.,np.inf]),rows([2.],[-.1]),rows([2.,2.],[.8,.8]),rows([2.]*16,[.01]*16)]
        duplicate=rows([2.,2.]);duplicate['code']='1000';cases.append(duplicate)
        for frame in cases:
            with self.subTest(frame=frame.shape),self.assertRaises(ValueError):self.solve(frame)
        with self.assertRaises(ValueError):auction_targets(rows([2.]),cap=1.,score_definition='')
        with self.assertRaises(ValueError):self.solve(rows([2.]),cap=np.nan)

    def test_hysteresis_is_explicit_priority_adjustment(self):
        frame=rows([2.,2.04],[.5,0.])
        result=self.solve(frame,incumbent_hurdle=.05)
        self.assertAlmostEqual(result['targets'].iloc[0].auction_effective_score,2.1)
        self.assertEqual(result['targets'].iloc[1].auction_effective_score,2.04)
        self.assertEqual(result['score_definition'],'fixture-v1')

    def test_generated_legal_states_reconcile_and_never_expand_guards(self):
        rng=np.random.default_rng(927)
        for count in range(1,41):
            weights=np.zeros(count)
            held=min(count,12)
            weights[:held]=rng.dirichlet(np.ones(held))*.6
            frame=rows((1+rng.random(count)*4).tolist(),weights.tolist())
            frame['legal']=rng.random(count)>.2
            cap=float(rng.random())
            result=self.solve(frame,cap=cap,concentration_power=float(rng.uniform(1,4)))
            with self.subTest(count=count,cap=cap):
                self.assertLessEqual(result['K'],15)
                self.assertGreaterEqual(result['cash_weight'],0)
                self.assertLessEqual(result['stock_weight'],cap+1e-10)
                self.assertAlmostEqual(result['cash_weight']+result['stock_weight'],1.)
                self.assertTrue(result['targets'].loc[~frame.legal,'target_weight'].eq(0).all())


if __name__=='__main__':unittest.main()
