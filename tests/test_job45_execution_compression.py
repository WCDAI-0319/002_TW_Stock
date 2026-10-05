"""Frozen-V5 quantity, mandatory-event and retry-state contract tests."""
import copy
import hashlib
import unittest
from unittest.mock import patch

from CODE.research import job4_rotation_replay as replay
from CODE.research.job4_rotation_execution import new_wallet, rebalance_wallet
from CODE.research.job45_execution_compression import CompressionPolicy, CompressionChain
from CODE.research.job45_execution_compression_study import measurement_records, read_summary_attempts
from tests.test_job4_rotation_execution import identity, targets


def parameters(**changes):
    return dict(cap=1., decision_date='2020-01-02', execution_date='2020-01-03',
                next_session='2020-01-03', accepted_identities={'1000': identity()},
                cost_bps=10., no_trade_band_bps=25., **changes)


class CompressionTests(unittest.TestCase):
    def funded(self):
        return rebalance_wallet(new_wallet(1000000.), targets(['1000'], [.5]),
                                {'1000': 100.}, **parameters())['wallet']

    def test_noop_exact_native_and_input_wallet_immutable(self):
        w = self.funded(); t = targets(['1000'], [.55], reasons=['ADD'])
        before = copy.deepcopy(w); original_t = t.copy(deep=True)
        expected = rebalance_wallet(w, t, {'1000': 100.}, **parameters())
        policy = CompressionPolicy({'name': 'NONE'})
        actual, pending = policy.rebalance(w, t, {'1000': 100.}, **parameters())
        self.assertEqual(expected, actual)
        self.assertEqual(w, before); self.assertTrue(t.equals(original_t))
        self.assertEqual(policy.session, 0)
        policy.commit(pending); self.assertEqual(policy.session, 1)

    def test_original_invalid_target_cannot_be_hidden_by_policy(self):
        policy = CompressionPolicy({'name': 'UNCHANGED', 'unchanged_target': True})
        bad = targets(['1000'], [-.1])
        with self.assertRaises(ValueError):
            policy.rebalance(self.funded(), bad, {'1000': 100.}, **parameters())
        self.assertEqual(policy.session, 0)

    def test_unknown_or_invalid_policy_parameters_fail_closed(self):
        for config in [{'name':'BAD','future_score':1}, {'name':'BAD','cooldown_sessions':0},
                       {'name':'BAD','minimum_delta_bps':float('nan')}]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                CompressionPolicy(config)

    def test_minimum_delta_suppresses_small_routine_but_not_G(self):
        policy = CompressionPolicy({'name':'DELTA75','minimum_delta_bps':75.})
        w = self.funded()
        routine = targets(['1000'], [.504], reasons=['ADD'])
        result, pending = policy.rebalance(w, routine, {'1000':100.}, **parameters())
        self.assertEqual(result['action_count'], 0)
        self.assertGreater(pending['diagnostic']['effective_band_bps'], 25.)
        mandatory = targets(['1000'], [.496], reasons=['G_REDUCTION'])
        result, _ = policy.rebalance(w, mandatory, {'1000':100.}, **parameters())
        self.assertEqual(result['action_count'], 1)
        self.assertEqual(result['actions'][0]['reason'], 'G_REDUCTION')

    def test_cooldown_uses_actual_prior_orders_and_preserves_G(self):
        policy = CompressionPolicy({'name':'COOLDOWN2','cooldown_sessions':2})
        w = self.funded()
        first, pending = policy.rebalance(w, targets(['1000'], [.6], reasons=['ADD']),
                                          {'1000':100.}, **parameters())
        policy.commit(pending)
        held = first['wallet']
        result, _ = policy.rebalance(held, targets(['1000'], [.7], reasons=['ADD']),
                                     {'1000':100.}, **parameters())
        self.assertEqual(result['action_count'], 0)
        result, _ = policy.rebalance(held, targets(['1000'], [.4], reasons=['G_REDUCTION']),
                                     {'1000':100.}, **parameters())
        self.assertEqual(result['actions'][0]['reason'], 'G_REDUCTION')

    def test_persistence_requires_two_successful_sessions(self):
        policy = CompressionPolicy({'name':'PERSIST2','routine_persistence':2})
        w = self.funded(); t = targets(['1000'], [.6], reasons=['ADD'])
        first, pending = policy.rebalance(w, t, {'1000':100.}, **parameters())
        repeat, _ = policy.rebalance(w, t, {'1000':100.}, **parameters())
        self.assertEqual(first['action_count'], 0); self.assertEqual(repeat['action_count'], 0)
        self.assertEqual(policy.session, 0)
        policy.commit(pending)
        second, _ = policy.rebalance(w, t, {'1000':100.}, **parameters())
        self.assertEqual(second['action_count'], 1)
        with self.assertRaises(ValueError): policy.commit(pending)

    def test_zero_band_fallback_disables_every_compression(self):
        policy = CompressionPolicy({'name':'COMBINED','minimum_delta_bps':150.,
                                    'routine_persistence':3,'admission_persistence':3})
        t = targets(['1000'], [.504], reasons=['ADD']); w = self.funded()
        args = parameters(); args['no_trade_band_bps'] = 0.
        expected = rebalance_wallet(w, t, {'1000':100.}, **args)
        result, pending = policy.rebalance(w, t, {'1000':100.}, **args)
        self.assertEqual(result, expected)
        self.assertEqual(pending['diagnostic']['compression_bypass'], 'NATIVE_ZERO_BAND_FALLBACK')

    def test_admission_delay_preserves_original_identity_validation(self):
        policy = CompressionPolicy({'name':'ADMISSION2','admission_persistence':2})
        w = new_wallet(1000000.); t = targets(['1000'], [.5])
        first, pending = policy.rebalance(w, t, {'1000':100.}, **parameters())
        self.assertEqual(first['action_count'], 0); policy.commit(pending)
        second, _ = policy.rebalance(w, t, {'1000':100.}, **parameters())
        self.assertEqual(second['action_count'], 1)
        bad = parameters(); bad['accepted_identities'] = {}
        with self.assertRaises(ValueError): policy.rebalance(w,t,{'1000':100.},**bad)

    def test_paired_replacement_keeps_incumbent_and_delays_new_admission(self):
        policy = CompressionPolicy({'name':'REPLACE2','replacement_persistence':2})
        w = self.funded(); t = targets(['1000','2000'], [0.,.5], reasons=['REPLACEMENT','NEW_ENTRY'])
        args = parameters(); args['accepted_identities']['2000'] = identity('2000','NATIVE_ACCEPTED_2')
        prices = {'1000':100.,'2000':100.}
        first, pending = policy.rebalance(w,t,prices,**args)
        self.assertEqual(first['action_count'], 0); policy.commit(pending)
        second, _ = policy.rebalance(w,t,prices,**args)
        self.assertEqual(second['action_count'], 2)

    def test_unchanged_targets_include_acceptance_identity_and_keep_tracking_facts(self):
        policy = CompressionPolicy({'name':'UNCHANGED','unchanged_target':True})
        w = self.funded(); t = targets(['1000'], [.5], reasons=['ADD'])
        _, pending = policy.rebalance(w,t,{'1000':100.},**parameters()); policy.commit(pending)
        result, pending = policy.rebalance(w,t,{'1000':120.},**parameters())
        self.assertEqual(result['action_count'], 0)
        self.assertTrue(pending['diagnostic']['target_signature_unchanged'])
        self.assertGreater(pending['diagnostic']['suppressed_delta_notional'],0.)
        args = parameters(); args['accepted_identities']['1000'] = identity(name='CHANGED_IDENTITY')
        result, pending = policy.rebalance(w,t,{'1000':120.},**args)
        self.assertFalse(pending['diagnostic']['target_signature_unchanged'])
        self.assertEqual(result['action_count'],1)

    def test_rank_policy_requires_actual_frozen_quality_scores(self):
        policy = CompressionPolicy({'name':'RANK2','minimum_rank_improvement':2})
        with self.assertRaisesRegex(ValueError,'quality'):
            policy.rebalance(self.funded(),targets(['1000'],[.6],reasons=['ADD']),{'1000':100.},**parameters())

    def test_rank_improvement_is_computed_from_unchanged_scores(self):
        policy=CompressionPolicy({'name':'RANK2','minimum_rank_improvement':2})
        t=targets(['1000','2000','3000'],[.6,0.,0.],reasons=['ADD','NEW_ENTRY','NEW_ENTRY'])
        t['original_quality_score']=[1.,2.,3.]
        prices={'1000':100.,'2000':100.,'3000':100.}
        first,pending=policy.rebalance(self.funded(),t,prices,**parameters());policy.commit(pending)
        t.target_weight=[.7,0.,0.]
        held=first['wallet']
        same,_=policy.rebalance(held,t,prices,**parameters())
        self.assertEqual(same['action_count'],0)
        t['original_quality_score']=[3.,2.,1.]
        improved,_=policy.rebalance(held,t,prices,**parameters())
        self.assertEqual(improved['action_count'],1)

    def test_replacement_deferral_bypasses_when_incumbent_exceeds_new_G_cap(self):
        policy=CompressionPolicy({'name':'REPLACE2','replacement_persistence':2})
        t=targets(['1000','2000'],[0.,.4],reasons=['REPLACEMENT','NEW_ENTRY'])
        args=parameters();args['cap']=.4
        args['accepted_identities']['2000']=identity('2000','NATIVE_ACCEPTED_2')
        result,pending=policy.rebalance(self.funded(),t,{'1000':100.,'2000':100.},**args)
        self.assertEqual(result['action_count'],2)
        self.assertEqual(pending['diagnostic']['compression_bypass'],'G_OR_HOLDING_FEASIBILITY')

    def test_wrapper_native_retry_commits_once_and_restores_global_alias(self):
        policy = CompressionPolicy({'name':'DELTA75','minimum_delta_bps':75.})
        chain = CompressionChain.__new__(CompressionChain)
        chain.policy = policy; chain.diagnostics = []
        w = self.funded(); t=targets(['1000'],[.6],reasons=['ADD'])
        class RetryingCore:
            def step(self, decision, execution):
                try: replay.rebalance_wallet(w,t,{'1000':100.},**parameters())
                except ValueError:
                    args=parameters();args['no_trade_band_bps']=0.
                    replay.rebalance_wallet(w,t,{'1000':100.},**args)
        chain.core = RetryingCore()
        native = replay.rebalance_wallet
        expected = rebalance_wallet(w,t,{'1000':100.},**parameters())
        with patch('CODE.research.job45_execution_compression.native_rebalance',
                   side_effect=[expected, ValueError('guard conflict'), expected]):
            chain.step(None,None)
        self.assertIs(replay.rebalance_wallet,native)
        self.assertEqual(policy.session,1);self.assertEqual(len(chain.diagnostics),1)

    def test_wrapper_failure_does_not_commit_policy_state(self):
        chain=CompressionChain.__new__(CompressionChain)
        chain.policy=CompressionPolicy({'name':'NONE'});chain.diagnostics=[]
        class BrokenCore:
            def step(self, *_): raise ValueError('source clock invalid')
        chain.core=BrokenCore(); native=replay.rebalance_wallet
        with self.assertRaisesRegex(ValueError,'source clock'): chain.step(None,None)
        self.assertIs(replay.rebalance_wallet,native);self.assertEqual(chain.policy.session,0)


class ExactOutcomeTests(unittest.TestCase):
    def cases(self): return [{'cell':{'identity':c},'cost_bps':10.} for c in ['A','B']]
    def failure(self, cell):
        return dict(cell=cell,cost_bps=10.,date='2017-01-04',error_type='ValueError',
                    reason='exact native guard',completed_sessions=1)
    def result(self, metrics, failures):
        return dict(state='INCOMPLETE_EXACT_GUARD_OR_SOURCE',metrics=metrics,failures=failures,
                    completed_cases=len(metrics),compared_cases=2,sessions=2,
                    artifacts=[dict(path='DATA/derived/new/summary.csv',hash_mode='RAW_BYTES',sha256='x'*64,rows=2)])

    def summaries(self,result):
        rows=[]
        for case in self.cases():
            cell=case['cell']['identity']
            failure=next((f for f in result['failures'] if f['cell']==cell and f['cost_bps']==10.),None)
            rows.append(dict(cell=cell,cost_bps=10.,
                             state='COMPLETE_RESEARCH_PROTOCOL' if cell+'::COST_10' in result['metrics'] else 'INCOMPLETE',
                             completed_sessions=failure['completed_sessions'] if failure else 1))
        return rows

    def resolve(self,result,rows=None):
        return measurement_records(self.cases(),result,report_path='RESULTS/new.json',
                                   summary_rows=self.summaries(result) if rows is None else rows)

    def test_mixed_completed_and_blocked_have_exact_distinct_bindings(self):
        result=self.result({'A::COST_10':{'actions':1}},[self.failure('B')])
        rows=self.resolve(result)
        self.assertEqual(rows[0]['outcome'],'COMPLETED');self.assertEqual(rows[0]['metric_reference'],'A::COST_10')
        self.assertEqual(rows[1]['outcome'],'BLOCKED_EXACT_GUARD_OR_SOURCE')
        self.assertNotIn('metric_reference',rows[1])
        self.assertEqual(rows[1]['exact_failure'],result['failures'][0])
        self.assertEqual(rows[1]['failure_reference']['records_pointer'],'/failures/0')

    def test_all_blocked_create_no_dangling_metric_references(self):
        result=self.result({},[self.failure('A'),self.failure('B')])
        rows=self.resolve(result)
        self.assertEqual(len(rows),2);self.assertTrue(all('metric_reference' not in r for r in rows))
        self.assertTrue(all(r['outcome']=='BLOCKED_EXACT_GUARD_OR_SOURCE' for r in rows))

    def test_global_incomplete_calendar_retains_attempt_without_rejection(self):
        rows=self.resolve(self.result({},[]))
        self.assertTrue(all(r['outcome']=='INCOMPLETE_RETAINED_CASE_ATTEMPT' for r in rows))
        self.assertTrue(all(r['disposition']=='RESEARCH_ONLY' and 'metric_reference' not in r for r in rows))
        self.assertEqual(rows[1]['attempt_reference']['selector'],dict(cell='B',cost_bps=10.,state='INCOMPLETE'))

    def test_foreign_duplicate_wrong_cost_missing_and_contradictory_failures_reject(self):
        wrong=self.failure('B');wrong['cost_bps']=25.
        bad=[self.result({},[self.failure('OTHER')]),self.result({},[wrong]),
             self.result({},[self.failure('A'),self.failure('A')]),
             self.result({'A::COST_10':{}},[self.failure('A'),self.failure('B')])]
        for result in bad:
            with self.subTest(result=result),self.assertRaises(ValueError):
                self.resolve(result)

    def test_incomplete_A_and_guard_failed_B_both_keep_exact_outcomes(self):
        rows=self.resolve(self.result({},[self.failure('B')]))
        self.assertEqual(rows[0]['outcome'],'INCOMPLETE_RETAINED_CASE_ATTEMPT')
        self.assertEqual(rows[0]['completed_sessions'],1)
        self.assertEqual(rows[1]['outcome'],'BLOCKED_EXACT_GUARD_OR_SOURCE')
        self.assertTrue(all('metric_reference' not in r for r in rows))

    def test_summary_missing_duplicate_foreign_wrong_cost_and_contradictions_reject(self):
        result=self.result({},[self.failure('B')]);rows=self.summaries(result)
        wrong=copy.deepcopy(rows);wrong[0]['cost_bps']=25.
        foreign=copy.deepcopy(rows);foreign[0]['cell']='OTHER'
        contradiction=copy.deepcopy(rows);contradiction[0]['state']='COMPLETE_RESEARCH_PROTOCOL'
        count=copy.deepcopy(rows);count[1]['completed_sessions']=2
        for bad in [rows[:1],[rows[0],rows[0]],wrong,foreign,contradiction,count]:
            with self.subTest(rows=bad),self.assertRaises(ValueError): self.resolve(result,bad)
        complete=self.result({'A::COST_10':{}},[self.failure('B')])
        bad=self.summaries(complete);bad[0]['state']='INCOMPLETE'
        with self.assertRaises(ValueError):self.resolve(complete,bad)

    def test_new_summary_bytes_and_row_count_are_verified_without_filesystem_writes(self):
        raw=b'cell,cost_bps,state,completed_sessions\nA,10,INCOMPLETE,1\nB,10,INCOMPLETE,1\n'
        result=self.result({},[])
        result['artifacts'][0]['sha256']=hashlib.sha256(raw).hexdigest()
        with patch('pathlib.Path.read_bytes',return_value=raw):
            rows=read_summary_attempts('.',result)
            self.assertEqual(self.resolve(result,rows)[0]['completed_sessions'],1)
            bad=copy.deepcopy(result);bad['artifacts'][0]['sha256']='0'*64
            with self.assertRaisesRegex(ValueError,'hash mismatch'):read_summary_attempts('.',bad)
            bad=copy.deepcopy(result);bad['artifacts'][0]['rows']=3
            with self.assertRaisesRegex(ValueError,'row count'):read_summary_attempts('.',bad)


if __name__ == '__main__': unittest.main()
