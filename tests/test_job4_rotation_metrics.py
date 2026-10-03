import copy
import unittest

import numpy as np
import pandas as pd

from CODE.research import job4_rotation_metrics as metrics
from CODE.research.job4_rotation_execution import new_wallet


def lot(identity,code,quantity,pool='MAIN'):
    return {'lot_id':identity+'::fill','accepted':{'identity':identity,'code':code,'origin_pool':pool},
            'quantity':quantity,'current_pool':pool}


class MetricsTests(unittest.TestCase):
    def test_quantity_price_and_cost_pnl_reconciles_exact_nav(self):
        before={'cash':100.,'lots':[lot('a','1101',10.)]}
        after={'cash':38.,'lots':[lot('a','1101',15.)]}
        # Overnight gain20, intraday gain15, fees2:200->233.
        out=metrics.accounting_attribution(before,after,{'1101':10.},{'1101':12.},{'1101':13.},
            [{'code':'1101','direction':'BUY','fees':2.,'lot_ids':['a::fill']}])
        self.assertAlmostEqual(sum(out['code_pnl'].values()),33.)
        self.assertAlmostEqual(out['identity_pnl']['a'],33.)
        self.assertAlmostEqual(out['pool_pnl']['MAIN'],33.)

    def test_exit_fees_and_zero_after_quantity_reconcile(self):
        before={'cash':0.,'lots':[lot('a','1101',10.)]};after={'cash':119.,'lots':[]}
        out=metrics.accounting_attribution(before,after,{'1101':10.},{'1101':12.},{'1101':13.},
            [{'code':'1101','fees':1.,'lot_id':'a::fill','accepted_identity':'a'}])
        self.assertAlmostEqual(out['code_pnl']['1101'],19.)

    def test_promotion_separates_current_pool_from_immutable_origin(self):
        before={'cash':0.,'lots':[lot('a','1101',10.,'ACTIVATION')]}
        after=copy.deepcopy(before);after['lots'][0]['current_pool']='MAIN'
        out=metrics.accounting_attribution(before,after,{'1101':10.},{'1101':11.},{'1101':12.},[])
        self.assertEqual(out['pool_pnl'],{'ACTIVATION':10.,'MAIN':10.})
        self.assertEqual(out['origin_pnl'],{'ACTIVATION':20.})

    def test_prorata_multi_identity_reduction_preserves_attribution(self):
        before={'cash':0.,'lots':[lot('a','1101',8.),lot('b','1101',2.)]}
        after={'cash':59.5,'lots':[lot('a','1101',4.),lot('b','1101',1.)]}
        out=metrics.accounting_attribution(before,after,{'1101':10.},{'1101':12.},{'1101':13.},
            [{'code':'1101','direction':'SELL','fees':.5,'lot_ids':['a::fill','b::fill']}])
        self.assertAlmostEqual(out['identity_pnl']['a'],19.6)
        self.assertAlmostEqual(out['identity_pnl']['b'],4.9)

    def test_hidden_cash_injection_or_inconsistent_fee_rejects(self):
        before={'cash':100.,'lots':[]};after={'cash':110.,'lots':[]}
        with self.assertRaisesRegex(ValueError,'NAV attribution'):metrics.accounting_attribution(before,after,{},{},{},[])

    def daily(self):
        return pd.DataFrame({'date':['2023-12-28','2023-12-29','2024-01-02','2024-12-31'],
            'nav':[100.,110.,99.,132.],'holdings':[0,1,1,1],'stock_fraction':[0.,.9,.8,.8],
            'effective_holdings':[0.,1.,1.,1.],'fees':[0.,1.,1.,1.],
            'turnover_notional':[0.,100.,20.,10.],'action_count':[0,1,1,1],
            'G_cap':[1.,1.,1.,1.],'activation_fraction':[0.,0.,0.,0.],
            'unused_G_open':[1.,.1,.2,.2]})

    def test_same_chain_years_are_carry_not_independent_wallets(self):
        r=metrics.performance_summary(self.daily(),{'1101':24.,'1102':8.},initial=100.)
        self.assertAlmostEqual(r['same_chain_cagr'],1.32**.5-1.)
        self.assertAlmostEqual(r['annual'][2023],.1)
        self.assertAlmostEqual(r['annual'][2024],.2)
        self.assertAlmostEqual(r['mdd'],-.1)
        self.assertAlmostEqual(r['top1_net_pnl_share'],.75)
        self.assertAlmostEqual(r['strongest_year_excluded_cagr'],.1)

    def test_complete_range_is_required_for_formal_protocol(self):
        with self.assertRaisesRegex(ValueError,'full 2017-2025'):
            metrics.performance_summary(self.daily(),{},initial=100.,require_complete=True)

    def test_contributor_subtraction_is_diagnostic_not_removal_replay(self):
        r=metrics.performance_summary(self.daily(),{'1101':24.,'1102':8.},initial=100.)
        self.assertEqual(r['largest_contributor'],'1101')
        self.assertAlmostEqual(r['attribution_subtraction_terminal_wealth'],108.)
        self.assertFalse(r['largest_contributor_removal_replay_performed'])

    def test_match_benchmark_requires_same_daily_clock(self):
        daily=self.daily();benchmark=pd.DataFrame({'date':daily.date,'normalized_nav':[1.,1.05,1.,1.2]})
        r=metrics.matched_benchmark_summary(daily,benchmark)
        self.assertAlmostEqual(r['annual'][2024],1.2/1.05-1.)
        benchmark=benchmark.iloc[:-1]
        with self.assertRaisesRegex(ValueError,'matched benchmark clock'):metrics.matched_benchmark_summary(daily,benchmark)

    def test_sealed_or_duplicate_dates_reject(self):
        daily=self.daily();daily.loc[3,'date']='2026-01-02'
        with self.assertRaises(ValueError):metrics.performance_summary(daily,{},initial=100.)
        daily=self.daily();daily.loc[3,'date']=daily.date.iloc[2]
        with self.assertRaises(ValueError):metrics.performance_summary(daily,{},initial=100.)


if __name__=='__main__':unittest.main()
