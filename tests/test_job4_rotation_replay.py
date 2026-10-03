import copy
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import job4_rotation_replay as replay


def observations(date, n=3):
    return pd.DataFrame({
        'date': pd.Timestamp(date), 'code': [str(1101+i) for i in range(n)],
        'open': 10., 'close': 10., 'ret20_percentile': np.linspace(.95, .75, n),
        'M_ret20': (np.linspace(.95, .75, n)+.5)**1.3,
        'M_green_interaction': 1., 'i_revenue_available': True,
        'i_revenue_confirmed': True, 'I_revenue_layer1': 1.4**1.3,
        'I_revenue_layer2': 1.25, 'research_feature_eligible': True,
        'trend_valid': True, 'observed_tradability_proxy': True,
        'main_entry_eligible': True, 'tier_identity': 'MONSTER50_CORE',
        'G_deployable_cap': 1., 'G_state': 'GREEN',
        'revenue_available_at': pd.Timestamp(date),
    })


def native(signals):
    return pd.DataFrame([{
        'signal_date': signal, 'entry_date': entry, 'exit_date': exit_,
        'code': code, 'lane': 'MONSTER50', 'tier_identity': 'MONSTER50_CORE',
        'entry_tier': np.nan, 'policy_id': 'M50_TERMINAL_40BD',
        'exit_reason': 'TERMINAL_40BD',
    } for signal, entry, exit_, code in signals])


class SourceReplayTests(unittest.TestCase):
    def test_matched_matrix_has_unique_formed_cells(self):
        cells = replay.predeclared_cells()
        self.assertEqual(len(cells), 33)
        self.assertEqual(len({c['identity'] for c in cells}), 33)
        base = [c for c in cells if c['stage'] == 'I2_REPEAT_CONCENTRATION']
        self.assertEqual(len(base), 20)
        self.assertEqual({c['concentration'] for c in base}, set(replay.POLICY_FAMILY))

    def test_i1_retained_i2_ablation_and_prior_are_exact(self):
        f = observations('2024-01-02')
        base = replay.score_observations(f, i2=False)
        expected = (1.4**1.3 * f.M_ret20 *
                    replay.ALLOCATION_034_WEIGHTS['MONSTER50_CORE']**1.3)
        np.testing.assert_allclose(base, expected)
        np.testing.assert_allclose(replay.score_observations(f, i2=True), base*1.25)

    def test_outcomes_and_legacy_score_cannot_enter_score(self):
        f = observations('2024-01-02')
        a = replay.score_observations(f, i2=True)
        f['exit_price'] = 1e99; f['realized_return'] = 1e80
        f['native_signal_score'] = 1e88; f['analysis_reference_score'] = 1e77
        np.testing.assert_array_equal(a, replay.score_observations(f, i2=True))

    def test_unavailable_activation_prior_stays_neutral(self):
        f = observations('2024-01-02'); f['tier_identity'] = np.nan
        np.testing.assert_allclose(replay.score_observations(f, i2=False), f.I_revenue_layer1*f.M_ret20)

    def test_future_revenue_clock_and_unknown_native_prior_reject(self):
        f = observations('2024-01-02'); f['revenue_available_at'] = pd.Timestamp('2024-01-03')
        with self.assertRaises(ValueError): replay.score_observations(f, i2=True)
        f['revenue_available_at'] = pd.Timestamp('2024-01-02'); f['tier_identity'] = 'INVENTED'
        with self.assertRaises(ValueError): replay.score_observations(f, i2=True)

    def test_repeat_uses_past_funded_same_key_calendar_window(self):
        history = [('1101::MONSTER50::MONSTER50_CORE', pd.Timestamp('2024-01-01'), 'a')]
        self.assertEqual(replay.repeat_multiplier(history, '1101::MONSTER50::MONSTER50_CORE', '2024-01-10', True), 1.5)
        self.assertEqual(replay.repeat_multiplier(history, '1101::MONSTER50::MONSTER50_CORE', '2024-01-12', True), 1.)
        self.assertEqual(replay.repeat_multiplier(history, '1101::OTHER', '2024-01-10', True), 1.)
        self.assertEqual(replay.repeat_multiplier(history, '1101::MONSTER50::MONSTER50_CORE', '2024-01-10', False), 1.)
        history.append((history[0][0], pd.Timestamp('2024-01-09'), 'b'))
        self.assertEqual(replay.repeat_multiplier(history, history[0][0], '2024-01-10', True), 1.25)
        with self.assertRaises(ValueError): replay.repeat_multiplier(history, history[0][0], '2024-01-08', True)

    def target_frame(self, n=18):
        f = observations('2024-01-02', n)
        f['current_weight'] = 0.; f['current_pool'] = 'CASH_OR_UNHELD'
        f['legal'] = True; f['tradable'] = True
        f['final_score'] = np.linspace(3., 1.5, n); f['repeat_multiplier'] = 1.
        f.loc[n-1, 'repeat_multiplier'] = 1.5
        return f

    def test_ranking_only_preserves_raw_quality_and_replaces_valid_held(self):
        f = self.target_frame(); f.loc[14, ['current_weight','current_pool']] = [.2, 'MAIN']
        r = replay.integrated_targets(f, cap=1., concentration='broad', channel='ranking_only')
        t = r['targets'].set_index('code')
        self.assertEqual(r['quality_deployment_fraction'], 1.)
        np.testing.assert_array_equal(t.final_score, f.set_index('code').loc[t.index].final_score)
        self.assertEqual(t.loc[f.code.iloc[14], 'reason'], 'REPLACEMENT')
        self.assertGreater(t.loc[f.code.iloc[-1], 'target_weight'], 0.)

    def test_target_only_preserves_raw_selection_and_deployment(self):
        f = self.target_frame()
        a = replay.integrated_targets(f, cap=1., concentration='broad', channel='none')
        b = replay.integrated_targets(f, cap=1., concentration='broad', channel='target_only')
        self.assertEqual(set(a['targets'].loc[a['targets'].target_weight.gt(0), 'code']),
                         set(b['targets'].loc[b['targets'].target_weight.gt(0), 'code']))
        # Boost the highest selected name: weights change, deployment does not.
        f.loc[0, 'repeat_multiplier'] = 1.5
        b = replay.integrated_targets(f, cap=1., concentration='broad', channel='target_only')
        self.assertAlmostEqual(a['stock_weight'], b['stock_weight'])
        self.assertGreater(b['targets'].iloc[0].target_weight, a['targets'].iloc[0].target_weight)

    def test_hurdle_only_cannot_manufacture_quality_budget(self):
        f = self.target_frame(2); f['final_score'] = [.9, .8]
        f.loc[0, ['current_weight','current_pool','repeat_multiplier']] = [.2, 'MAIN', 1.5]
        r = replay.integrated_targets(f, cap=1., concentration='broad', channel='hurdle_only')
        self.assertEqual(r['stock_weight'], 0.)
        self.assertEqual(r['quality_deployment_fraction'], 0.)

    def test_compact_solver_keeps_global_main_trigger(self):
        f = self.target_frame(30); f['final_score'] = .5; f['main_entry_eligible'] = False
        f.loc[29, 'main_entry_eligible'] = True
        r = replay.integrated_targets(f, cap=1., concentration='broad', channel='none', activation='m65')
        self.assertFalse(r['true_main_empty']); self.assertEqual(r['stock_weight'], 0.)

    def small_replay(self, activation='off', cost=10.):
        dates = ['2023-12-28','2023-12-29','2024-01-02','2024-01-03']
        frames = [observations(d, 1) for d in dates]
        for f in frames[1:]: f['main_entry_eligible'] = False
        frames[2]['open'] = 11.; frames[2]['close'] = 12.
        rows = native([('2023-12-28','2023-12-29','2024-01-03','1101')])
        return replay.replay_frames(frames, rows, dict(i2=False, repeat=False,
            concentration='broad', channel='none', main='fullmarket', activation=activation,
            hurdle=0., band=0.), cost_bps=cost,
            source_path='DATA/derived/native.csv.gz', source_sha256='a'*64,
            book_bindings={2023: ('DATA/derived/book2023.csv.gz','b'*64),
                           2024: ('DATA/derived/book2024.csv.gz','c'*64)})

    def test_continuous_wallet_quantity_basis_carries_year_boundary(self):
        r = self.small_replay()
        self.assertEqual(len(r['daily']), 4)
        self.assertEqual(r['daily'][2]['cash_injections'], 0.)
        self.assertGreater(r['daily'][2]['holdings'], 0)
        self.assertGreater(r['daily'][2]['nav'], 1_000_000.)
        self.assertTrue(r['year_boundary_carries'][0]['exact_wallet_state_preserved'])
        self.assertTrue(all(a['execution_date'] > a['decision_date'] for a in r['actions']))
        self.assertEqual(r['daily'][-1]['holdings'], 0)

    def test_exact_source_lot_exit_not_future_score_or_outcome(self):
        r = self.small_replay()
        exits = [a for a in r['actions'] if a['reason'] == 'EXIT']
        self.assertEqual(exits[0]['execution_date'], '2024-01-03')
        self.assertIn('NATIVE_CURRENT_SOURCE_ROW', exits[0]['accepted_identity'])
        self.assertNotIn('Run1', exits[0]['accepted_identity'])
        self.assertEqual(r['accepted_metadata'][0]['entry_tier'], 'UNAVAILABLE_CURRENT_NATIVE_TIER')

    def test_source_clock_mismatch_rejects_instead_of_relabelling(self):
        frames = [observations(d, 1) for d in ['2024-01-02','2024-01-03']]
        rows = native([('2024-01-02','2024-01-02','2024-01-03','1101')])
        with self.assertRaises(ValueError): replay.native_records(rows, 'DATA/native.csv','a'*64)
        frames[0]['G_deployable_cap'] = [np.nan]
        with self.assertRaises(ValueError): replay.integrated_targets(self.target_frame(), cap=np.nan, concentration='broad', channel='none')

    def test_activation_admission_separate_from_missing_native_main(self):
        f = self.target_frame(2); f['main_entry_eligible'] = False
        r = replay.integrated_targets(f, cap=.75, concentration='broad', channel='none', activation='m70_i')
        self.assertTrue(r['true_main_empty'])
        self.assertTrue(r['targets'].loc[r['targets'].target_weight.gt(0)].target_pool.eq('ACTIVATION').all())

    def test_future_features_outcomes_and_volume_cannot_change_prior_actions(self):
        dates=['2024-01-02','2024-01-03','2024-01-04','2024-01-05']
        frames=[observations(d,1) for d in dates]
        for f in frames[1:]: f['main_entry_eligible']=False
        rows=native([('2024-01-02','2024-01-03','2024-01-05','1101')])
        cell=dict(i2=False,repeat=False,concentration='broad',channel='none',main='fullmarket',activation='off')
        args=dict(cost_bps=10.,source_path='DATA/native.csv',source_sha256='a'*64,
                  book_bindings={2024:('DATA/book.csv','b'*64)})
        a=replay.replay_frames(frames,rows,cell,**args)
        altered=copy.deepcopy(frames)
        altered[1]['volume']=0;altered[1]['high']=1e9;altered[1]['low']=.001
        altered[-1]['M_ret20']=1e99
        rows['realized_return']=1e88;rows['exit_price']=1e99
        b=replay.replay_frames(altered,rows,cell,**args)
        self.assertEqual(a['actions'],b['actions'])
        self.assertEqual(a['daily'][:-1],b['daily'][:-1])

    def test_source_drift_rejects_before_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);path=root/replay.BINDING_PATH;path.parent.mkdir(parents=True)
            source=root/'DATA/source.csv';source.parent.mkdir(exist_ok=True);source.write_text('changed')
            path.write_text(json.dumps({'source_bindings':[{'path':'DATA/source.csv','sha256':'0'*64}]}))
            with self.assertRaisesRegex(ValueError,'source hash drift'):replay.verified_sources(root)

    def test_activation_promotion_keeps_origin_and_accepted_metadata(self):
        frames=[observations(d,1) for d in ['2024-01-02','2024-01-03','2024-01-04','2024-01-05']]
        frames[0]['main_entry_eligible']=False
        frames[2]['main_entry_eligible']=False;frames[3]['main_entry_eligible']=False
        rows=native([('2024-01-03','2024-01-04','2024-01-05','1101')])
        cell=dict(i2=False,repeat=False,concentration='broad',channel='none',main='fullmarket',activation='m70_i')
        r=replay.replay_frames(frames,rows,cell,cost_bps=10.,source_path='DATA/native.csv',source_sha256='a'*64,
            book_bindings={2024:('DATA/book.csv','b'*64)})
        self.assertTrue(r['promotion_events'])
        promoted=r['promotion_events'][0]
        meta=next(m for m in r['accepted_metadata'] if m['identity']==promoted['accepted_identity_preserved'])
        self.assertEqual(meta['origin_pool'],'ACTIVATION')
        self.assertEqual(meta['accepted_entry_date'],'2024-01-03')
        self.assertEqual(meta['lifecycle_rule'],'DAILY_ACTIVATION_QUALITY_AND_MAIN_RETURN')
        self.assertEqual([a for a in r['actions'] if a['reason']=='EXIT'][0]['execution_date'],'2024-01-05')

    def test_current_missing_quote_blocks_fixed_g_instead_of_fabricating_sale(self):
        frames=[observations(d,1) for d in ['2024-01-02','2024-01-03','2024-01-04']]
        frames[1]['main_entry_eligible']=False;frames[1]['G_deployable_cap']=0.;frames[1]['G_state']='RED'
        frames[2]['main_entry_eligible']=False;frames[2]['open']=np.nan
        rows=native([('2024-01-02','2024-01-03','2024-01-04','1101')])
        cell=dict(i2=False,repeat=False,concentration='broad',channel='none',main='fullmarket',activation='off')
        with self.assertRaisesRegex(ValueError,'G_CAP_BLOCKED_BY_UNTRADABLE_HOLDINGS'):
            replay.replay_frames(frames,rows,cell,cost_bps=10.,source_path='DATA/native.csv',source_sha256='a'*64,
                book_bindings={2024:('DATA/book.csv','b'*64)})


if __name__ == '__main__': unittest.main()
