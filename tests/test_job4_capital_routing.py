import unittest

import numpy as np
import pandas as pd

from CODE.research.job4_capital_routing import route_targets, MAIN_POLICIES, ACTIVATION_POLICIES
from CODE.research.job4_capital_auction import AuctionInfeasible


def universe(scores, weights=None, pools=None, entries=None, ranks=None):
    n=len(scores)
    return pd.DataFrame({'code': [str(1000+i) for i in range(n)],
        'final_score': scores, 'current_weight': weights or [0.]*n,
        'current_pool': pools or ['CASH_OR_UNHELD']*n,
        'main_entry_eligible': entries or [False]*n,
        'ret20_percentile': ranks or [.7]*n,
        'research_feature_eligible': True, 'trend_valid': True,
        'i_revenue_confirmed': True, 'legal': True, 'tradable': True})


class CapitalRoutingTests(unittest.TestCase):
    def solve(self, frame, main='fullmarket', activation='m65', cap=1., **params):
        return route_targets(frame, cap=cap, score_definition='explicit-routing-fixture-v1',
            main_policy=main, activation_policy=activation, concentration_policy='broad', **params)

    def test_residual_cash_with_main_holding_never_triggers_activation(self):
        frame=universe([2., 50.], [.1, 0.], ['MAIN', 'CASH_OR_UNHELD'])
        result=self.solve(frame)
        self.assertFalse(result['true_main_empty'])
        self.assertEqual(result['targets'].target_weight.iloc[1], 0.)

    def test_main_signal_without_holdings_prevents_activation(self):
        frame=universe([2., 50.], entries=[True, False])
        result=self.solve(frame)
        self.assertFalse(result['true_main_empty'])
        self.assertGreater(result['targets'].target_weight.iloc[0], 0.)
        self.assertEqual(result['targets'].target_weight.iloc[1], 0.)

    def test_even_illegal_locked_main_holding_prevents_empty_trigger(self):
        frame=universe([2., 50.], [.1, 0.], ['MAIN', 'CASH_OR_UNHELD'])
        frame.loc[0, ['legal', 'tradable']]=False
        result=self.solve(frame)
        self.assertFalse(result['true_main_empty'])
        self.assertEqual(result['targets'].target_weight.iloc[1], 0.)
        self.assertAlmostEqual(result['targets'].target_weight.iloc[0], .1)

    def test_refill_uses_only_existing_main_while_rerank_allows_challengers(self):
        frame=universe([3., 5.], [.2, 0.], ['MAIN', 'CASH_OR_UNHELD'], [False, True])
        refill=self.solve(frame, main='refill');rerank=self.solve(frame)
        self.assertEqual(refill['targets'].target_weight.iloc[1], 0.)
        self.assertGreater(refill['targets'].target_weight.iloc[0], .2)
        self.assertGreater(rerank['targets'].target_weight.iloc[1], 0.)
        self.assertGreater(rerank['routing_attribution']['challenger_entry_weight'], 0.)

    def test_hybrid_prioritizes_held_quality_without_manufacturing_deployment(self):
        frame=universe([1.2, 1.2], [.1, 0.], ['MAIN', 'CASH_OR_UNHELD'], [False, True])
        full=self.solve(frame);hybrid=self.solve(frame, main='hybrid')
        self.assertGreater(hybrid['targets'].target_weight.iloc[0], full['targets'].target_weight.iloc[0])
        self.assertAlmostEqual(full['stock_weight'], .2)
        self.assertAlmostEqual(hybrid['stock_weight'], .2)

    def test_h20_hysteresis_reuses_the_exact_hybrid_numeric_candidate(self):
        frame=universe([3., 4.], [.2, 0.], ['MAIN', 'CASH_OR_UNHELD'], [False, True])
        hybrid=self.solve(frame, main='hybrid')
        h20=self.solve(frame, main='fullmarket', incumbent_hurdle=.2)
        pd.testing.assert_frame_equal(hybrid['targets'], h20['targets'])

    def test_activation_scans_explicit_wider_quality_floor_only_when_main_empty(self):
        frame=universe([3., 3., 3.], ranks=[.66, .64, .72])
        broad=self.solve(frame, activation='m65');confirmed=self.solve(frame, activation='m70_i')
        self.assertTrue(broad['true_main_empty'])
        self.assertTrue(broad['targets'].target_weight.iloc[[0, 2]].gt(0).all())
        self.assertEqual(broad['targets'].target_weight.iloc[1], 0.)
        self.assertEqual(confirmed['targets'].target_weight.iloc[0], 0.)
        self.assertGreater(confirmed['targets'].target_weight.iloc[2], 0.)
        frame.loc[2, 'i_revenue_confirmed']=False
        self.assertEqual(self.solve(frame, activation='m70_i')['K'], 0)

    def test_activation_cannot_buy_weak_untradable_or_trend_invalid_names(self):
        frame=universe([.8, 10., 10.]);frame.loc[1, 'tradable']=False;frame.loc[2, 'trend_valid']=False
        self.assertEqual(self.solve(frame)['K'], 0)
        self.assertEqual(self.solve(frame, activation='off')['cash_weight'], 1.)

    def test_main_return_has_priority_and_proposes_promotion_or_surrender(self):
        frame=universe([3., 4., 5.], [.2, .2, 0.], ['ACTIVATION', 'ACTIVATION', 'CASH_OR_UNHELD'], [True, False, True])
        before=frame.copy(deep=True);result=self.solve(frame);targets=result['targets']
        self.assertFalse(result['true_main_empty'])
        self.assertEqual(result['promotion_codes'], ['1000'])
        self.assertEqual(result['surrender_codes'], ['1001'])
        self.assertGreater(targets.target_weight.iloc[0], 0.)
        self.assertEqual(targets.target_pool.iloc[0], 'MAIN')
        self.assertEqual(targets.target_weight.iloc[1], 0.)
        self.assertEqual(targets.routing_cause.iloc[1], 'ACTIVATION_SURRENDER_TO_MAIN')
        pd.testing.assert_frame_equal(frame, before)

    def test_untradable_activation_surrender_stays_pending_and_reserves_capital(self):
        frame=universe([3., 5.], [.2, 0.], ['ACTIVATION', 'CASH_OR_UNHELD'], [False, True]);frame.loc[0, 'tradable']=False
        result=self.solve(frame, cap=.6)
        self.assertAlmostEqual(result['targets'].target_weight.iloc[0], .2)
        self.assertEqual(result['targets'].target_pool.iloc[0], 'ACTIVATION')
        self.assertEqual(result['targets'].routing_cause.iloc[0], 'ACTIVATION_SURRENDER_PENDING_UNTRADABLE')
        self.assertLessEqual(result['stock_weight'], .6+1e-10)
        with self.assertRaises(AuctionInfeasible):self.solve(frame, cap=.1)

    def test_multiple_challengers_can_overtake_without_weakest_one_limit(self):
        frame=universe([2.]*15+[5., 6.], [.04]*15+[0., 0.], ['MAIN']*15+['CASH_OR_UNHELD']*2, [False]*15+[True]*2)
        result=self.solve(frame, incumbent_hurdle=.2)
        self.assertTrue(result['targets'].target_weight.iloc[-2:].gt(0).all())
        self.assertEqual(int(result['targets'].target_weight.iloc[:15].eq(0).sum()), 2)
        self.assertEqual(result['K'], 15)

    def test_hysteresis_suppresses_micro_rank_overtake(self):
        frame=universe([2.]*15+[2.05, 2.06], [.04]*15+[0., 0.], ['MAIN']*15+['CASH_OR_UNHELD']*2, [False]*15+[True]*2)
        zero=self.solve(frame, incumbent_hurdle=0.);hurdle=self.solve(frame, incumbent_hurdle=.1)
        self.assertTrue(zero['targets'].target_weight.iloc[-2:].gt(0).all())
        self.assertTrue(hurdle['targets'].target_weight.iloc[-2:].eq(0).all())
        self.assertAlmostEqual(zero['stock_weight'], hurdle['stock_weight'])

    def test_daily_revalidation_removes_yesterday_activation_admission(self):
        frame=universe([3.], [.2], ['ACTIVATION'])
        self.assertGreater(self.solve(frame)['targets'].target_weight.iloc[0], 0.)
        frame['trend_valid']=False
        self.assertEqual(self.solve(frame)['targets'].target_weight.iloc[0], 0.)

    def test_invalid_actual_pool_flags_and_rank_fail_closed(self):
        for column,value in [('current_pool', 'UNKNOWN'), ('main_entry_eligible', 'False'), ('ret20_percentile', 2.)]:
            frame=universe([3.], [.2], ['MAIN']);frame[column]=value
            with self.subTest(column=column),self.assertRaises(ValueError):self.solve(frame)
        with self.assertRaises(ValueError):self.solve(universe([3.]), main='unknown')
        with self.assertRaises(ValueError):self.solve(universe([3.]), activation='unknown')

    def test_family_generated_states_share_cash_g_and_fifteen_guard(self):
        rng=np.random.default_rng(20261004)
        for main in MAIN_POLICIES:
            for activation in ACTIVATION_POLICIES:
                for empty in [False, True]:
                    frame=universe(list(rng.uniform(.5, 5., 24)), [.1]+[0.]*23,
                        ['ACTIVATION' if empty else 'MAIN']+['CASH_OR_UNHELD']*23,
                        [False]+[not empty]*23, list(rng.uniform(.5, .9, 24)))
                    result=self.solve(frame, main, activation, cap=.7)
                    self.assertLessEqual(result['K'], 15)
                    self.assertLessEqual(result['stock_weight'], .7+1e-10)
                    self.assertAlmostEqual(result['stock_weight']+result['cash_weight'], 1.)
                    self.assertEqual(result['true_main_empty'], empty)
                    self.assertFalse(result['fills_performed'])


if __name__=='__main__':unittest.main()
