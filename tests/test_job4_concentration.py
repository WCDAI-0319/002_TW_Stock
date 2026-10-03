import unittest

import numpy as np
import pandas as pd

from CODE.research.job4_capital_auction import auction_targets, AuctionInfeasible
from CODE.research.job4_concentration import concentration_targets, POLICY_FAMILY


def rows(scores, weights=None):
    return pd.DataFrame({'code': [str(1000+i) for i in range(len(scores))],
        'final_score': scores, 'current_weight': weights or [0.]*len(scores),
        'legal': True, 'tradable': True})


class ConcentrationTests(unittest.TestCase):
    def solve(self, frame, policy='adaptive_gap', cap=1., **parameters):
        return concentration_targets(frame, policy=policy, cap=cap,
            score_definition='explicit-fixture-score-v1', **parameters)

    def test_fixed_family_is_matched_to_existing_auction(self):
        frame=rows([4., 3., 2., 1.1])
        for policy,power in [('broad', 1.), ('medium', 2.), ('concentrated', 4.)]:
            result=self.solve(frame, policy)
            expected=auction_targets(frame, cap=1., score_definition='explicit-fixture-score-v1',
                                     concentration_power=power)
            pd.testing.assert_frame_equal(result['targets'], expected['targets'])
            self.assertEqual(result['cash_weight'], expected['cash_weight'])

    def test_concentrating_shifts_capital_toward_high_quality(self):
        frame=rows([5., 3., 2.])
        results=[self.solve(frame, p) for p in ['broad', 'medium', 'concentrated']]
        self.assertLess(results[0]['targets'].target_weight.iloc[0], results[1]['targets'].target_weight.iloc[0])
        self.assertLess(results[1]['targets'].target_weight.iloc[0], results[2]['targets'].target_weight.iloc[0])
        self.assertGreater(results[0]['effective_holdings'], results[2]['effective_holdings'])

    def test_adaptive_policies_respond_to_quality_not_raw_count(self):
        for policy in ['adaptive_gap', 'adaptive_hhi']:
            dominant=self.solve(rows([10.]+[2.]*8), policy)
            peers=self.solve(rows([3.]*9), policy)
            self.assertGreater(dominant['concentration_power'], peers['concentration_power'])
            self.assertLess(dominant['effective_holdings'], peers['effective_holdings'])
            extended=self.solve(rows([10.]+[2.]*8+[.8]*40), policy)
            np.testing.assert_allclose(dominant['targets'].target_weight,
                                       extended['targets'].target_weight.iloc[:9])
            self.assertEqual(dominant['concentration_power'], extended['concentration_power'])

    def test_many_ordinary_names_cannot_manufacture_deployment(self):
        for policy in POLICY_FAMILY:
            one=self.solve(rows([1.2]), policy)
            many=self.solve(rows([1.2]*12), policy)
            self.assertAlmostEqual(one['stock_weight'], .2)
            self.assertAlmostEqual(many['stock_weight'], .2)
            self.assertAlmostEqual(many['cash_weight'], .8)

    def test_cash_and_empty_universe_need_no_minimum_holdings(self):
        for scores in [[], [.5, 1., .8]]:
            for policy in POLICY_FAMILY:
                result=self.solve(rows(scores), policy)
                self.assertEqual(result['K'], 0)
                self.assertEqual(result['cash_weight'], 1.)
                self.assertEqual(result['concentration_diagnostics']['quality_effective_names'], 0.)

    def test_illegal_untradable_quality_does_not_control_concentration(self):
        frame=rows([4., 2., 1000., 500.])
        frame.loc[2, 'legal']=False; frame.loc[3, 'tradable']=False
        for policy in POLICY_FAMILY:
            full=self.solve(frame, policy); lawful=self.solve(frame.iloc[:2], policy)
            self.assertEqual(full['concentration_power'], lawful['concentration_power'])
            np.testing.assert_allclose(full['targets'].target_weight.iloc[:2], lawful['targets'].target_weight)

    def test_locked_holdings_reserve_weight_slots_and_fixed_g(self):
        frame=rows([100.]+[3.]*30, [.2]+[0.]*30);frame.loc[0, 'tradable']=False
        for policy in POLICY_FAMILY:
            result=self.solve(frame, policy, cap=.7)
            self.assertAlmostEqual(result['targets'].target_weight.iloc[0], .2)
            self.assertLessEqual(result['K'], 15)
            self.assertLessEqual(result['stock_weight'], .7+1e-10)
            with self.assertRaises(AuctionInfeasible): self.solve(frame, policy, cap=.1)

    def test_cap_zero_retains_cash_and_original_score_identity(self):
        for policy in POLICY_FAMILY:
            result=self.solve(rows([100., 10.]), policy, cap=0.)
            self.assertEqual(result['K'], 0);self.assertEqual(result['cash_weight'], 1.)
            self.assertEqual(result['score_definition'], 'explicit-fixture-score-v1')
            self.assertFalse(result['fills_performed'])

    def test_diagnostics_are_decision_state_and_target_distribution(self):
        result=self.solve(rows([4., 2., 1.], [.1, .2, 0.]), cap=.8)
        d=result['concentration_diagnostics']
        self.assertAlmostEqual(d['top1_top2_excess_gap'], 2/3)
        self.assertAlmostEqual(d['top1_topN_excess_ratio'], .75)
        self.assertAlmostEqual(d['quality_effective_names'], 1.6)
        self.assertAlmostEqual(d['actual_stock_load'], .3)
        self.assertAlmostEqual(d['held_score_weighted_mean'], 8/3)
        self.assertEqual(d['strong_breadth'], 2)
        self.assertEqual(d['target_effective_holdings'], result['effective_holdings'])

    def test_permutation_and_lexical_ties_preserve_targets(self):
        frame=rows([3.]*20)
        for policy in POLICY_FAMILY:
            a=self.solve(frame, policy);b=self.solve(frame.sample(frac=1.,random_state=5), policy)
            pd.testing.assert_series_equal(a['targets'].set_index('code').target_weight.sort_index(),
                                           b['targets'].set_index('code').target_weight.sort_index())

    def test_invalid_policy_and_attempted_power_override_fail_closed(self):
        with self.assertRaises(ValueError):self.solve(rows([2.]), 'unknown')
        with self.assertRaises(ValueError):self.solve(rows([2.]), concentration_power=3.)
        bad=rows([2.]);bad['legal']='False'
        with self.assertRaises(ValueError):self.solve(bad)

    def test_generated_states_preserve_full_vector_invariants(self):
        rng=np.random.default_rng(20261003)
        for _ in range(25):
            frame=rows(list(rng.uniform(.2, 8., 24)))
            frame['legal']=rng.random(24)>.2
            cap=float(rng.uniform(0., 1.))
            for policy in POLICY_FAMILY:
                result=self.solve(frame, policy, cap=cap)
                self.assertLessEqual(result['K'], 15)
                self.assertLessEqual(result['stock_weight'], cap+1e-10)
                self.assertAlmostEqual(result['stock_weight']+result['cash_weight'], 1.)
                self.assertTrue(result['targets'].target_weight.ge(0).all())
                self.assertTrue(result['targets'].loc[~frame.legal, 'target_weight'].eq(0).all())


if __name__=='__main__':unittest.main()
