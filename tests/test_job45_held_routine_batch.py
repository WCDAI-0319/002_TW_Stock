"""Held-only trigger population, successful-order clocks and native defenses."""
import copy
import unittest
from unittest.mock import patch

from CODE.research.job4_rotation_execution import new_wallet, rebalance_wallet, wallet_value
from CODE.research.job45_portfolio_batch import BatchPolicy, direct
from CODE.research.job45_held_routine_batch import HeldRoutinePolicy, HeldRoutineChain, run_held_study
from CODE.research import job45_portfolio_batch as batch
from tests.test_job4_rotation_execution import identity, targets
from tests.test_job45_execution_compression import parameters


class HeldRoutineTests(unittest.TestCase):
    def config(self, **changes):
        return dict(name='HELD_ROUTINE_GROSS_DELTA_250', mode='held_budget',
                    routine_delta_budget_bps=250., max_wait_sessions=5, **changes)

    def funded(self):
        return rebalance_wallet(new_wallet(1000000.), targets(['1000'], [.5]),
                                {'1000': 100.}, **parameters())['wallet']

    def ready(self, session=1, last=0):
        p=HeldRoutinePolicy(self.config());p.session=session;p.last_held_routine_execution_session=last
        return p

    def two(self):
        return {**parameters(), 'accepted_identities':{'1000':identity(), '2000':identity('2000','LATEST')}}

    def test_entry_trigger_no_longer_executes_collateral_small_held_add(self):
        w=self.funded();t=targets(['1000','2000'],[.505,.1],reasons=['ADD','NEW_ENTRY']);q={'1000':100.,'2000':100.}
        old=BatchPolicy(dict(name='G250',mode='budget',routine_delta_budget_bps=250.,max_wait_sessions=5))
        old.session=1;old.last_routine_execution_session=0
        before,_=old.rebalance(w,t,q,**self.two());self.assertEqual(before['action_count'],2)
        actual,pending=self.ready().rebalance(w,t,q,**self.two())
        self.assertEqual(actual['action_count'],1);self.assertEqual(actual['actions'][0]['code'],'2000')
        self.assertEqual(actual['actions'][0]['reason'],'NEW_ENTRY')
        self.assertLess(pending['diagnostic']['routine_portfolio_delta_bps'],250.)
        self.assertGreater(pending['diagnostic']['aggregate_routine_portfolio_delta_bps'],250.)
        self.assertEqual(actual['wallet']['lots'][0],w['lots'][0])

    def test_entry_only_order_does_not_reset_held_clock(self):
        p=self.ready();w=self.funded();t=targets(['1000','2000'],[.505,.1],reasons=['ADD','NEW_ENTRY'])
        _,pending=p.rebalance(w,t,{'1000':100.,'2000':100.},**self.two());p.commit(pending)
        self.assertEqual(p.session,2);self.assertEqual(p.last_held_routine_execution_session,0)

    def test_maxwait_uses_latest_target_and_resets_only_actual_held_order(self):
        p=self.ready(session=5);w=self.funded();t=targets(['1000'],[.51],reasons=['ADD'])
        actual,pending=p.rebalance(w,t,{'1000':100.},**parameters())
        self.assertEqual(actual,rebalance_wallet(w,t,{'1000':100.},**parameters()))
        p.commit(pending);self.assertEqual(p.last_held_routine_execution_session,5)

    def test_no_order_evaluation_does_not_reset_wait(self):
        p=self.ready(session=5);w=self.funded();v=wallet_value(w,{'1000':100.});weight=v['quantities']['1000']*100/v['nav']
        actual,pending=p.rebalance(w,targets(['1000'],[weight],reasons=['ADD']),{'1000':100.},**parameters())
        self.assertEqual(actual['action_count'],0);p.commit(pending);self.assertEqual(p.last_held_routine_execution_session,0)

    def test_native_zero_band_is_exact_full_original_fallback(self):
        p=self.ready();w=self.funded();t=targets(['1000','2000'],[.505,.1],reasons=['ADD','NEW_ENTRY']);q={'1000':100.,'2000':100.};params={**self.two(),'no_trade_band_bps':0}
        actual,pending=p.rebalance(w,t,q,**params)
        self.assertEqual(actual,rebalance_wallet(w,t,q,**params));self.assertEqual(pending['diagnostic']['compression_bypass'],'NATIVE_ZERO_BAND_FALLBACK')

    def test_G_infeasible_held_deferral_uses_full_proposal(self):
        p=self.ready();w=self.funded();t=targets(['1000','2000'],[.495,.1],reasons=['RANK_DEMOTION_REDUCE','NEW_ENTRY']);q={'1000':100.,'2000':100.};params={**self.two(),'cap':.595}
        actual,pending=p.rebalance(w,t,q,**params)
        self.assertEqual(actual,rebalance_wallet(w,t,q,**params));self.assertEqual(pending['diagnostic']['compression_bypass'],'G_OR_HOLDING_FEASIBILITY')

    def test_native_G_reduction_is_never_deferred_or_clock_reset(self):
        p=self.ready();w=self.funded();t=targets(['1000'],[.3],reasons=['G_REDUCTION'])
        actual,pending=p.rebalance(w,t,{'1000':100.},**parameters())
        self.assertEqual(actual,rebalance_wallet(w,t,{'1000':100.},**parameters()));p.commit(pending);self.assertEqual(p.last_held_routine_execution_session,0)

    def test_replacement_is_immediate(self):
        p=self.ready();w=self.funded();t=targets(['1000','2000'],[0.,.5],reasons=['REPLACEMENT','NEW_ENTRY']);q={'1000':100.,'2000':100.}
        actual,pending=p.rebalance(w,t,q,**self.two())
        self.assertEqual(actual,rebalance_wallet(w,t,q,**self.two()));p.commit(pending);self.assertEqual(p.last_held_routine_execution_session,0)

    def test_original_invalid_or_omitted_held_target_is_never_hidden(self):
        p=self.ready();w=self.funded()
        for t in [targets(['1000'],[-.1]),targets(['2000'],[.1])]:
            with self.subTest(target=t.code.tolist()),self.assertRaises(ValueError):p.rebalance(w,t,{'1000':100.,'2000':100.},**self.two())
        self.assertEqual(p.session,1);self.assertEqual(p.last_held_routine_execution_session,0)

    def test_repeated_preview_and_stale_commit_are_pure(self):
        p=self.ready();w=self.funded();t=targets(['1000'],[.505],reasons=['ADD']);before=copy.deepcopy(p.__dict__)
        a,x=p.rebalance(w,t,{'1000':100.},**parameters());b,y=p.rebalance(w,t,{'1000':100.},**parameters())
        self.assertEqual(a,b);self.assertEqual(x,y);self.assertEqual(p.__dict__,before)
        p.commit(x);after=copy.deepcopy(p.__dict__)
        with self.assertRaises(ValueError):p.commit(x)
        self.assertEqual(p.__dict__,after)

    def test_first_held_order_initializes_clock_and_inputs_are_immutable(self):
        p=HeldRoutinePolicy(self.config());w=self.funded();old=copy.deepcopy(w);t=targets(['1000'],[.505],reasons=['ADD']);before=t.copy(deep=True)
        actual,pending=p.rebalance(w,t,{'1000':100.},**parameters());self.assertEqual(actual['action_count'],1)
        self.assertEqual(w,old);self.assertTrue(t.equals(before));p.commit(pending);self.assertEqual(p.last_held_routine_execution_session,0)

    def test_wrong_scope_and_extra_parameters_fail_closed(self):
        valid=self.config()
        for change in [dict(mode='budget'),dict(future_alpha=1),dict(max_wait_sessions=0),dict(routine_delta_budget_bps=float('nan'))]:
            with self.subTest(change=change),self.assertRaises(ValueError):HeldRoutinePolicy({**valid,**change})

    def test_runner_restores_both_factories_after_failure(self):
        original=batch.BatchChain;original_direct=direct.CompressionChain
        def failure(*args,**kw):
            self.assertIs(batch.BatchChain,HeldRoutineChain);raise ValueError('retained failure')
        with patch.object(batch,'run_batch_study',side_effect=failure),self.assertRaisesRegex(ValueError,'retained failure'):
            run_held_study('.',protocol='unused',report='unused',output='unused',unit_id='TEST')
        self.assertIs(batch.BatchChain,original);self.assertIs(direct.CompressionChain,original_direct)


if __name__=='__main__':unittest.main()
