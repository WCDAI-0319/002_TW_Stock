"""Portfolio-wide execution cadence and gross-delta causal contracts."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np

from CODE.research.job4_rotation_execution import new_wallet,rebalance_wallet
from CODE.research.job45_portfolio_batch import BatchPolicy,BatchChain,run_batch_study,direct
from tests.test_job4_rotation_execution import identity,targets
from tests.test_job45_execution_compression import parameters


class BatchTests(unittest.TestCase):
    def funded(self):
        return rebalance_wallet(new_wallet(1000000.),targets(['1000'],[.5]),{'1000':100.},**parameters())['wallet']

    def config(self,mode='cadence',**changes):
        return {'name':'BATCH','mode':mode,**({'cadence_sessions':2} if mode=='cadence' else {'routine_delta_budget_bps':250.,'max_wait_sessions':5}),**changes}

    def test_invalid_or_cross_mode_options_reject(self):
        for c in [self.config(cadence_sessions=0),self.config(cadence_sessions=1.5),self.config(cadence_sessions=True),self.config(mode='budget',routine_delta_budget_bps=float('nan')),self.config(mode='budget',max_wait_sessions=0),self.config(routine_delta_budget_bps=100),{'name':'X','mode':'future'}]:
            with self.subTest(config=c),self.assertRaises(ValueError):BatchPolicy(c)

    def test_cadence_first_epoch_executes_and_next_epoch_defers(self):
        p=BatchPolicy(self.config());w=self.funded();t=targets(['1000'],[.6],reasons=['ADD'])
        result,pending=p.rebalance(w,t,{'1000':100.},**parameters());self.assertEqual(result['action_count'],1);p.commit(pending)
        before=copy.deepcopy(w);old=t.copy(deep=True)
        result,pending=p.rebalance(w,t,{'1000':100.},**parameters())
        self.assertEqual(result['action_count'],0);self.assertEqual(p.session,1)
        self.assertEqual(w,before);self.assertTrue(t.equals(old));self.assertEqual(pending['diagnostic']['routine_cadence_phase'],1)
        p.commit(pending)
        result,_=p.rebalance(w,t,{'1000':100.},**parameters());self.assertEqual(result['action_count'],1)

    def test_original_invalid_target_is_never_hidden(self):
        p=BatchPolicy(self.config());p.session=1
        with self.assertRaises(ValueError):p.rebalance(self.funded(),targets(['1000'],[-.1]),{'1000':100.},**parameters())
        self.assertEqual(p.session,1)

    def test_native_zero_band_disables_deferral(self):
        p=BatchPolicy(self.config());p.session=1;w=self.funded();t=targets(['1000'],[.6],reasons=['ADD'])
        params=parameters();params['no_trade_band_bps']=0
        actual,pending=p.rebalance(w,t,{'1000':100.},**params)
        self.assertEqual(actual,rebalance_wallet(w,t,{'1000':100.},**params));self.assertEqual(pending['diagnostic']['compression_bypass'],'NATIVE_ZERO_BAND_FALLBACK')

    def test_mandatory_G_reduction_preserved_during_deferred_phase(self):
        p=BatchPolicy(self.config());p.session=1;w=self.funded();t=targets(['1000'],[.3],reasons=['G_REDUCTION'])
        actual,_=p.rebalance(w,t,{'1000':100.},**parameters());self.assertEqual(actual,rebalance_wallet(w,t,{'1000':100.},**parameters()))

    def test_G_infeasible_deferral_returns_original_full_proposal(self):
        p=BatchPolicy(self.config());p.session=1;w=self.funded();t=targets(['1000'],[.2],reasons=['RANK_DEMOTION_REDUCE'])
        params=parameters();params['cap']=.2
        actual,pending=p.rebalance(w,t,{'1000':100.},**params)
        self.assertEqual(actual,rebalance_wallet(w,t,{'1000':100.},**params));self.assertEqual(pending['diagnostic']['compression_bypass'],'G_OR_HOLDING_FEASIBILITY')

    def test_budget_first_epoch_executes_then_small_current_delta_waits(self):
        p=BatchPolicy(self.config('budget'));w=self.funded();t=targets(['1000'],[.505],reasons=['ADD'])
        first,pending=p.rebalance(w,t,{'1000':100.},**parameters());self.assertEqual(first['action_count'],1);p.commit(pending)
        result,pending=p.rebalance(w,t,{'1000':100.},**parameters());self.assertEqual(result['action_count'],0)
        self.assertAlmostEqual(pending['diagnostic']['routine_portfolio_delta_bps'],50.,delta=3.)
        self.assertEqual(p.last_routine_execution_session,0);self.assertEqual(pending['diagnostic']['routine_execution_age'],1)

    def test_budget_uses_gross_current_delta_without_signed_cancellation(self):
        p=BatchPolicy(self.config('budget',routine_delta_budget_bps=100.));w=rebalance_wallet(new_wallet(1000000.),targets(['1000','2000'],[.4,.4]),{'1000':100.,'2000':100.},**{**parameters(),'accepted_identities':{'1000':identity(),'2000':identity('2000','NATIVE_ACCEPTED_2')}})['wallet']
        p.session=1;p.last_routine_execution_session=0
        t=targets(['1000','2000'],[.41,.39],reasons=['ADD','RANK_DEMOTION_REDUCE']);params={**parameters(),'accepted_identities':{'1000':identity(),'2000':identity('2000','NATIVE_ACCEPTED_2')}}
        actual,pending=p.rebalance(w,t,{'1000':100.,'2000':100.},**params)
        self.assertEqual(actual['action_count'],2);self.assertGreater(pending['diagnostic']['routine_portfolio_delta_bps'],190.)

    def test_repeated_preview_does_not_accumulate_gross_delta_or_age(self):
        p=BatchPolicy(self.config('budget'));p.session=1;p.last_routine_execution_session=0;w=self.funded();t=targets(['1000'],[.51],reasons=['ADD'])
        a,one=p.rebalance(w,t,{'1000':100.},**parameters());b,two=p.rebalance(w,t,{'1000':100.},**parameters())
        self.assertEqual(a,b);self.assertEqual(one,two);self.assertEqual(p.session,1);self.assertEqual(p.last_routine_execution_session,0)

    def test_max_wait_executes_latest_target_and_identity_not_old_vector(self):
        p=BatchPolicy(self.config('budget'));p.session=5;p.last_routine_execution_session=0;w=self.funded()
        current=targets(['1000'],[.51],reasons=['ADD']);actual,pending=p.rebalance(w,current,{'1000':100.},**parameters())
        self.assertEqual(actual,rebalance_wallet(w,current,{'1000':100.},**parameters()));p.commit(pending)
        self.assertEqual(p.last_routine_execution_session,5)

    def test_no_order_evaluation_does_not_reset_max_wait_clock(self):
        p=BatchPolicy(self.config('budget'));p.session=5;p.last_routine_execution_session=0;w=self.funded()
        from CODE.research.job4_rotation_execution import wallet_value
        weight=wallet_value(w,{'1000':100.})['quantities']['1000']*100./wallet_value(w,{'1000':100.})['nav']
        result,pending=p.rebalance(w,targets(['1000'],[weight],reasons=['ADD']),{'1000':100.},**parameters());self.assertEqual(result['action_count'],0)
        p.commit(pending);self.assertEqual(p.last_routine_execution_session,0)

    def test_failed_or_stale_commit_does_not_reset_batch_clock(self):
        p=BatchPolicy(self.config());result,pending=p.rebalance(self.funded(),targets(['1000'],[.6],reasons=['ADD']),{'1000':100.},**parameters())
        self.assertIsNone(p.last_routine_execution_session);p.commit(pending);state=copy.deepcopy(p.__dict__)
        with self.assertRaises(ValueError):p.commit(pending)
        self.assertEqual(p.__dict__,state)

    def test_original_vector_cannot_omit_current_holding_during_deferred_phase(self):
        p=BatchPolicy(self.config());p.session=1;w=self.funded();t=targets(['2000'],[.3])
        params={**parameters(),'accepted_identities':{'1000':identity(),'2000':identity('2000','NATIVE_ACCEPTED_2')}}
        with self.assertRaisesRegex(ValueError,'target vector omits actual held identity'):
            p.rebalance(w,t,{'1000':100.,'2000':100.},**params)
        self.assertEqual(p.session,1)

    def test_release_uses_latest_unheld_accepted_identity(self):
        p=BatchPolicy(self.config('budget'));p.session=4;p.last_routine_execution_session=0
        w=new_wallet(1000000.);t=targets(['2000'],[.005]);quotes={'2000':100.}
        first_params={**parameters(),'accepted_identities':{'2000':identity('2000','FIRST')}}
        result,pending=p.rebalance(w,t,quotes,**first_params);self.assertEqual(result['action_count'],0)
        p.commit(pending)
        latest={**parameters(),'accepted_identities':{'2000':identity('2000','LATEST')}}
        result,pending=p.rebalance(w,t,quotes,**latest)
        self.assertEqual(result,rebalance_wallet(w,t,quotes,**latest))
        self.assertEqual(result['wallet']['lots'][0]['accepted']['identity'],'LATEST')


class AdapterTests(unittest.TestCase):
    def test_successful_string_repo_preserves_material_R4_typing(self):
        with tempfile.TemporaryDirectory() as directory:
            r=Path(directory);(r/'definition.json').write_text(json.dumps({'records':[{}],'material_model_definition_owner':'MODEL/modules/Portfolio_Execution/V39/MODULE_VERSION.json'}),encoding='utf8')
            original=direct.CompressionChain
            result={'records':[{'source_identity':'R3_CASE_RESULT::C::COST_10'}]}
            def delegate(repo,**kwargs):
                self.assertIsInstance(repo,Path)
                self.assertIs(direct.CompressionChain,BatchChain)
                return result
            with patch.object(direct,'run_compression_study',side_effect=delegate):
                actual=run_batch_study(directory,protocol='definition.json',report='result.json',output='out',unit_id='TEST')
            stored=json.loads((r/'result.json').read_text(encoding='utf8'))
            self.assertEqual(stored,actual)
            self.assertEqual(stored['source_identity'],'JOB45_PORTFOLIO_WIDE_BATCH_EXECUTION_STUDY')
            self.assertTrue(stored['requires_model_version'])
            self.assertTrue(stored['records'][0]['material_architecture_change'])
            self.assertEqual(stored['records'][0]['source_identity'],'R4_CASE_RESULT::C::COST_10')
            self.assertIs(direct.CompressionChain,original)

    def test_runner_retains_numeric_scalar_types_and_restores_factory(self):
        with tempfile.TemporaryDirectory() as directory:
            r=Path(directory);(r/'definition.json').write_text(json.dumps({'records':[{}],'material_model_definition_owner':'MODEL/modules/Portfolio_Execution/V39/MODULE_VERSION.json'}),encoding='utf8')
            original=direct.CompressionChain
            result={'records':[{'source_identity':'R3_CASE_RESULT::C::COST_10'}],'metrics':{'C':{'actions':np.int64(2),'cagr':np.float64(.123)}}}
            with patch.object(direct,'run_compression_study',return_value=result) as execute:
                actual=run_batch_study(r,protocol='definition.json',report='result.json',output='out',unit_id='TEST')
            stored=json.loads((r/'result.json').read_text(encoding='utf8'))
            self.assertIsInstance(stored['metrics']['C']['actions'],int);self.assertIsInstance(stored['metrics']['C']['cagr'],float)
            self.assertIs(direct.CompressionChain,original)
            self.assertEqual(actual['records'][0]['source_identity'],'R4_CASE_RESULT::C::COST_10')

    def test_failed_underlying_runner_restores_original_factory(self):
        original=direct.CompressionChain
        def fail(*args,**kwargs):
            self.assertIs(direct.CompressionChain,BatchChain);raise ValueError('retained underlying failure')
        with patch.object(direct,'run_compression_study',side_effect=fail),self.assertRaisesRegex(ValueError,'retained underlying failure'):
            run_batch_study(Path('.'),protocol='unused',report='unused',output='unused',unit_id='TEST')
        self.assertIs(direct.CompressionChain,original)


if __name__=='__main__':unittest.main()
