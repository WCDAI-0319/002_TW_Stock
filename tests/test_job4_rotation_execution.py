import copy
import unittest

import pandas as pd

from CODE.research.job4_rotation_execution import (
    new_wallet, wallet_value, rebalance_wallet, close_lots, derive_add_facts, close_then_reprice,
)


def identity(code='1000', name='NATIVE_ACCEPTED_1', pool='MAIN'):
    return {'identity':name,'code':code,'signal_date':'2020-01-02',
        'accepted_entry_date':'2020-01-03','entry_tier':'RAPID20_CORE',
        'repeat_key':code+'|Rapid20|RAPID20_CORE','origin_pool':pool,
        'source_path':'fixture-native-accepted.csv','source_sha256':'a'*64,
        'lifecycle_rule':'EXPLICIT_CURRENT_LIFECYCLE',
        'D3_predicate_status':'NOT_RUN1_D72','D5_predicate_status':'NOT_RUN1_D72'}


def targets(codes, weights, *, reasons=None, pools=None, tradable=None):
    return pd.DataFrame({'code':codes,'target_weight':weights,
        'reason':reasons or ['NEW_ENTRY']*len(codes),
        'target_pool':pools or ['MAIN']*len(codes),
        'tradable':tradable or [True]*len(codes),
        'causal_facts':['NEW_SIGNAL_ADD']*len(codes),'routing_cause':'NONE'})


class RotationExecutionTests(unittest.TestCase):
    def execute(self, wallet, vector, quotes, *, cap=1., cost=10., accepted=None, **params):
        return rebalance_wallet(wallet, vector, quotes, cap=cap,
            decision_date='2020-01-02', execution_date='2020-01-03',
            next_session='2020-01-03', cost_bps=cost,
            accepted_identities=accepted or {c:identity(c,c+'_ID') for c in vector.code}, **params)

    def funded(self, *, codes=None, weights=None, cost=0.):
        codes=codes or ['1000'];weights=weights or [1.]
        return self.execute(new_wallet(1000.),targets(codes,weights),
                            {c:100. for c in codes},cost=cost)['wallet']

    def test_fees_reconcile_nav_and_fixed_g_after_purchase(self):
        for cost in [5.,10.,25.]:
            for cap in [.5,1.]:
                result=self.execute(new_wallet(1000.),targets(['1000'],[cap]),{'1000':100.},cap=cap,cost=cost)
                expected_nav=1000/(1+cost/10000*cap)
                self.assertAlmostEqual(result['nav_after'],expected_nav)
                self.assertAlmostEqual(result['stock_after']/result['nav_after'],cap)
                self.assertAlmostEqual(result['wallet']['cash']+result['stock_after'],1000-result['fees'])
                self.assertGreaterEqual(result['wallet']['cash'],-1e-8)

    def test_code_capital_is_not_duplicated_across_accepted_lots(self):
        wallet=self.funded(weights=[.5]);old=copy.deepcopy(wallet['lots'][0]['accepted'])
        result=self.execute(wallet,targets(['1000'],[.8],reasons=['ADD']),{'1000':100.},cost=0.,
            accepted={'1000':identity('1000','SECOND_ACCEPTED')})
        self.assertEqual(len(result['wallet']['lots']),2)
        self.assertAlmostEqual(result['stock_after'],800.)
        self.assertEqual(result['wallet']['lots'][0]['accepted'],old)
        self.assertAlmostEqual(sum(x['quantity'] for x in result['wallet']['lots']),8.)

    def test_same_identity_add_retains_accepted_age_and_new_cost_basis(self):
        wallet=self.funded(weights=[.5]);meta=wallet['lots'][0]['accepted']
        result=self.execute(wallet,targets(['1000'],[.8],reasons=['ADD']),{'1000':120.},cost=0.,accepted={'1000':meta})
        lots=result['wallet']['lots']
        self.assertEqual(lots[0]['cost_basis'],100.)
        self.assertEqual(lots[1]['cost_basis'],120.)
        self.assertEqual(lots[0]['accepted'],lots[1]['accepted'])
        self.assertNotEqual(lots[0]['lot_id'],lots[1]['lot_id'])

    def test_exact_lot_exit_leaves_other_identity_and_basis_intact(self):
        wallet=self.funded(weights=[.5]);wallet=self.execute(wallet,targets(['1000'],[.8]),{'1000':100.},cost=0.,accepted={'1000':identity(name='SECOND')})['wallet']
        survivor=copy.deepcopy(wallet['lots'][1]);result=close_lots(wallet,[wallet['lots'][0]['lot_id']],{'1000':110.},cost_bps=10.)
        self.assertEqual(result['wallet']['lots'],[survivor])
        self.assertAlmostEqual(result['wallet']['cash'],200+550-.55)
        self.assertEqual(result['events'][0]['reason'],'EXIT')
        self.assertEqual(result['events'][0]['accepted_identity'],wallet['lots'][0]['accepted']['identity'])

    def test_unknown_lot_and_code_level_exit_request_fail_closed(self):
        wallet=self.funded();before=copy.deepcopy(wallet)
        for ids in [['1000'],['unknown'],[wallet['lots'][0]['lot_id']]*2]:
            with self.assertRaises(ValueError):close_lots(wallet,ids,{'1000':100.})
        self.assertEqual(wallet,before)

    def test_untradable_lot_exit_is_pending_without_quantity_or_cash_change(self):
        wallet=self.funded();result=close_lots(wallet,[wallet['lots'][0]['lot_id']],{},cost_bps=10.)
        self.assertEqual(result['wallet'],wallet)
        self.assertEqual(result['pending_lot_ids'],[wallet['lots'][0]['lot_id']])
        self.assertEqual(result['events'],[])

    def test_sales_fund_multiple_buys_and_maintain_actual_fifteen_guard(self):
        old=[str(1000+i) for i in range(15)];wallet=self.funded(codes=old,weights=[1/15]*15)
        new=['2000','2001'];vector=targets(old+new,[0.,0.]+[1/15]*13+[1/15]*2,
            reasons=['REPLACEMENT']*15+['NEW_ENTRY']*2)
        result=self.execute(wallet,vector,{c:100. for c in old+new},cost=0.)
        self.assertEqual(result['actions'][0]['direction'],'SELL')
        self.assertEqual(result['actual_holdings'],15)
        self.assertLessEqual(result['maximum_actual_holdings_during_execution'],15)
        self.assertEqual(result['action_count'],4)

    def test_no_fixed_action_cap_on_fifteen_exits(self):
        codes=[str(1000+i) for i in range(15)];wallet=self.funded(codes=codes,weights=[1/15]*15)
        result=self.execute(wallet,targets(codes,[0.]*15,reasons=['G_REDUCTION']*15),{c:100. for c in codes},cap=0.,cost=10.)
        self.assertEqual(result['action_count'],15)
        self.assertEqual(result['actual_holdings'],0)
        self.assertAlmostEqual(result['wallet']['cash'],999.)

    def test_promotion_preserves_accepted_identity_origin_age_and_basis(self):
        wallet=self.execute(new_wallet(1000.),targets(['1000'],[.5],pools=['ACTIVATION']),{'1000':100.},cost=0.,accepted={'1000':identity(pool='ACTIVATION')})['wallet'];meta=copy.deepcopy(wallet['lots'][0]['accepted'])
        result=self.execute(wallet,targets(['1000'],[.5],reasons=['MAINTAIN']),{'1000':100.},cost=0.)
        self.assertEqual(result['wallet']['lots'][0]['accepted'],meta)
        self.assertEqual(result['wallet']['lots'][0]['current_pool'],'MAIN')
        self.assertEqual(result['wallet']['lots'][0]['cost_basis'],100.)

    def test_stale_or_same_clock_targets_and_sealed_2026_fail(self):
        for decision,execution,next_day in [('2020-01-03','2020-01-03','2020-01-03'),('2020-01-02','2020-01-06','2020-01-03'),('2025-12-31','2026-01-02','2026-01-02')]:
            with self.assertRaises(ValueError):rebalance_wallet(new_wallet(1000.),targets(['1000'],[.5]),{'1000':100.},cap=1.,decision_date=decision,execution_date=execution,next_session=next_day,accepted_identities={'1000':identity()})

    def test_missing_identity_and_hindsight_signal_cannot_create_a_funded_lot(self):
        wallet=new_wallet(1000.);before=copy.deepcopy(wallet);meta=identity();meta['signal_date']='2020-01-03'
        for accepted in [{},{'1000':meta}]:
            with self.assertRaises(ValueError):rebalance_wallet(wallet,targets(['1000'],[1.]),{'1000':100.},cap=1.,decision_date='2020-01-02',execution_date='2020-01-03',next_session='2020-01-03',accepted_identities=accepted)
        self.assertEqual(wallet,before)

    def test_untradable_target_change_requires_daily_revalidation(self):
        wallet=self.funded(weights=[.5])
        with self.assertRaises(ValueError):self.execute(wallet,targets(['1000'],[0.],tradable=[False]),{'1000':100.})
        result=self.execute(wallet,targets(['1000'],[.5],tradable=[False]),{'1000':100.})
        self.assertEqual(result['wallet'],wallet)

    def test_missing_held_code_and_target_cap_overflow_reject(self):
        with self.assertRaises(ValueError):self.execute(self.funded(),targets(['2000'],[.5]),{'1000':100.,'2000':100.})
        with self.assertRaises(ValueError):self.execute(new_wallet(1000.),targets(['1000'],[.8]),{'1000':100.},cap=.5)
        codes=[str(1000+i) for i in range(16)]
        with self.assertRaises(ValueError):self.execute(new_wallet(1000.),targets(codes,[.03]*16),{c:100. for c in codes})

    def test_add_facts_use_current_previous_observed_state_only(self):
        previous=pd.DataFrame({'code':['1000'],'M_ret20':[1.],'i_revenue_confirmed':[False],'final_rank':[5.],'main_entry_eligible':[False]})
        current=pd.DataFrame({'code':['1000','2000'],'M_ret20':[1.5,2.],'i_revenue_confirmed':[True,True],'final_rank':[2.,1.],'main_entry_eligible':[True,False]})
        facts=derive_add_facts(current,previous,cap=.8,previous_cap=.5,released_capital=10.)
        self.assertTrue(facts.loc[0,['new_signal','i_confirmation_changed','momentum_strength_changed','rank_promoted','g_recovered','capital_released']].all())
        self.assertFalse(facts.loc[1,['i_confirmation_changed','momentum_strength_changed','rank_promoted']].any())

    def test_wallet_carries_quantity_cash_and_basis_across_year_boundary(self):
        wallet=self.funded(weights=[.5]);before=copy.deepcopy(wallet['lots'])
        result=rebalance_wallet(wallet,targets(['1000'],[.6],reasons=['MAINTAIN']),{'1000':150.},cap=1.,decision_date='2020-12-31',execution_date='2021-01-04',next_session='2021-01-04',cost_bps=0.,accepted_identities={})
        self.assertEqual(result['wallet']['lots'],before)
        self.assertEqual(result['wallet']['cash'],500.)
        self.assertEqual(result['nav_after'],1250.)

    def test_same_accepted_identity_cannot_change_original_metadata_on_add(self):
        wallet=self.funded(weights=[.5]);meta=copy.deepcopy(wallet['lots'][0]['accepted'])
        meta['entry_tier']='HINDSIGHT_STRONG'
        with self.assertRaises(ValueError):self.execute(wallet,targets(['1000'],[.8]),{'1000':100.},accepted={'1000':meta})

    def test_routine_band_defers_micro_adjustment_without_a_stale_order(self):
        wallet=self.funded(weights=[.5])
        result=self.execute(wallet,targets(['1000'],[.5002],reasons=['ADD']),{'1000':100.},no_trade_band_bps=10.)
        self.assertEqual(result['wallet'],wallet)
        self.assertEqual(result['action_count'],0)
        self.assertEqual(result['routine_band_skips'],1)

    def test_mandatory_exit_bypasses_routine_band(self):
        wallet=self.funded(weights=[.05])
        result=self.execute(wallet,targets(['1000'],[0.],reasons=['EXIT']),{'1000':100.},no_trade_band_bps=1000.)
        self.assertEqual(result['action_count'],1)
        self.assertEqual(result['actual_holdings'],0)

    def test_locked_quantity_stays_exact_while_fees_respect_post_cost_g(self):
        wallet=self.funded(weights=[.2]);quantity=wallet['lots'][0]['quantity']
        result=self.execute(wallet,targets(['1000','2000'],[.2,.5],tradable=[False,True]),
            {'1000':100.,'2000':100.},cap=.7,cost=25.)
        self.assertEqual(result['wallet']['lots'][0]['quantity'],quantity)
        self.assertAlmostEqual(result['stock_after']/result['nav_after'],.7)

    def test_exact_exit_happens_before_code_target_recomputation(self):
        wallet=self.funded(weights=[.5]);wallet=self.execute(wallet,targets(['1000'],[.8]),{'1000':100.},cost=0.,accepted={'1000':identity(name='SECOND')})['wallet']
        observed=[]
        def builder(after_exit):
            observed.append(wallet_value(after_exit,{'1000':100.})['quantities']['1000'])
            return targets(['1000'],[.5],reasons=['ADD'])
        result=close_then_reprice(wallet,[wallet['lots'][0]['lot_id']],{'1000':100.},{'1000':100.},builder,
            cap=1.,decision_date='2020-01-02',execution_date='2020-01-03',next_session='2020-01-03',cost_bps=0.,accepted_identities={'1000':identity(name='SECOND')})
        self.assertEqual(observed,[3.])
        self.assertAlmostEqual(result['stock_after'],500.)
        self.assertFalse(result['exact_Run1_D72_transfer'])


if __name__=='__main__':unittest.main()
