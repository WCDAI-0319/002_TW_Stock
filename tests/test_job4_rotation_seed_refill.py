"""Prepublication fixtures; uses existing source/accounting fixture owners."""
import copy,sys,unittest
from pathlib import Path
import pandas as pd
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from CODE.research.job4_rotation_seed_refill import SeedRefillChain,ADMISSION_POLICY
from CODE.research.job4_rotation_replay import ReplayChain,native_records
from CODE.research.job4_rotation_exit_clock import causal_exit_records,CLOCK
from CODE.research.job4_capital_auction import AuctionInfeasible
from tests.test_job4_rotation_replay import observations,native

def chain(cls=SeedRefillChain,activation='off'):
    rows=native([('2024-01-02','2024-01-03','2024-01-05','1101'),
                 ('2024-01-03','2024-01-04','2024-01-12','1102'),
                 ('2024-01-05','2024-01-08','2024-01-12','1102')])
    records,events=native_records(rows,'DATA/derived/fixture-native.csv.gz','a'*64)
    return cls(dict(identity='explicit-fixture',i2=False,repeat=False,concentration='broad',
        channel='none',main='fullmarket',activation=activation,hurdle=0.,band=0.,native_exit_clock=CLOCK,
        admission_policy=ADMISSION_POLICY),
        causal_exit_records(records),events,{2024:('DATA/derived/fixture-book.csv.gz','b'*64)},cost_bps=10.)

def frame(date,entries=(False,False)):
    f=observations(date,2);f['main_entry_eligible']=list(entries);return f

class SeedRefillTests(unittest.TestCase):
    def initial(self,c):
        a=frame('2024-01-02',(True,False));b=frame('2024-01-03');c.start(a);c.step(a,b);return b

    def test_cold_cash_seeds_exact_same_wallet_as_fullmarket(self):
        seeded=chain();full=chain(ReplayChain)
        self.initial(seeded);self.initial(full)
        self.assertGreater(seeded.daily[-1]['holdings'],0)
        self.assertEqual(seeded.wallet,full.wallet)
        self.assertEqual(seeded.actions,full.actions)
        self.assertEqual(seeded.daily[-1]['refill_admission_phase'],'MAIN_SEED')

    def test_incumbent_main_filters_new_challenger_without_changing_source(self):
        seeded=chain();full=chain(ReplayChain);self.initial(seeded);self.initial(full)
        decision=frame('2024-01-03',(False,True));execution=frame('2024-01-04')
        decision.loc[1,'M_ret20']=10.;before=decision.copy(deep=True)
        seeded.step(decision,execution);full.step(decision,execution)
        self.assertEqual({l['accepted']['code'] for l in seeded.wallet['lots']},{'1101'})
        self.assertIn('1102',{l['accepted']['code'] for l in full.wallet['lots']})
        pd.testing.assert_frame_equal(decision,before)
        self.assertEqual(seeded.daily[-1]['suppressed_unheld_main_signals'],1)

    def test_last_exact_native_exit_allows_same_open_new_seed_and_no_double_fees(self):
        seeded=chain();full=chain(ReplayChain);self.initial(seeded);self.initial(full)
        decision=frame('2024-01-05',(False,True));execution=frame('2024-01-08')
        seeded.step(decision,execution);full.step(decision,execution)
        self.assertEqual(seeded.wallet,full.wallet)
        self.assertEqual(seeded.actions,full.actions)
        self.assertEqual(len([a for a in seeded.actions if a['reason']=='EXIT']),1)
        self.assertEqual(seeded.daily[-1]['refill_admission_phase'],'MAIN_SEED')

    def test_due_unquoted_main_stays_pending_and_blocks_reseed(self):
        seeded=chain();self.initial(seeded)
        decision=frame('2024-01-05',(False,True));execution=frame('2024-01-08')
        execution.loc[0,'open']=float('nan')
        accepted=copy.deepcopy(seeded.wallet['lots'][0]['accepted'])
        seeded.step(decision,execution)
        self.assertEqual({l['accepted']['code'] for l in seeded.wallet['lots']},{'1101'})
        self.assertEqual(seeded.wallet['lots'][0]['accepted'],accepted)
        self.assertEqual(seeded.daily[-1]['pending_lots'],1)
        self.assertEqual(seeded.daily[-1]['refill_admission_phase'],'HELD_MAIN_AND_PROMOTION_ONLY')

    def test_existing_hard_g_guard_is_not_relaxed_for_pending_main(self):
        seeded=chain();self.initial(seeded)
        decision=frame('2024-01-05',(False,True));decision['G_deployable_cap']=0.;decision['G_state']='RED'
        execution=frame('2024-01-08');execution.loc[0,'open']=float('nan')
        with self.assertRaises(AuctionInfeasible):seeded.step(decision,execution)

    def test_true_empty_activation_matches_parent_without_raw_signal(self):
        seeded=chain(activation='m65');full=chain(ReplayChain,activation='m65')
        a=frame('2024-01-02');b=frame('2024-01-03');seeded.start(a);full.start(a)
        seeded.step(a,b);full.step(a,b)
        self.assertEqual(seeded.wallet,full.wallet)
        self.assertTrue(seeded.daily[-1]['true_main_empty'])
        self.assertEqual(seeded.daily[-1]['refill_admission_phase'],'WAIT_MAIN_SIGNAL_OR_ACTIVATION')

    def test_existing_main_keeps_source_backed_held_activation_promotion(self):
        c=chain(activation='m65')
        rows=native([('2024-01-03','2024-01-04','2024-01-12','1101')])
        records,events=native_records(rows,'DATA/derived/fixture-native.csv.gz','d'*64)
        c.records.update(causal_exit_records(records));c.events.update(events)
        a=frame('2024-01-02');b=frame('2024-01-03');c.start(a);c.step(a,b)
        original_act={l['accepted']['code']:copy.deepcopy(l['accepted']) for l in c.wallet['lots']}
        d=frame('2024-01-03',(True,False));e=frame('2024-01-04');e.loc[1,'open']=float('nan')
        c.step(d,e)
        self.assertTrue(any(l['current_pool']=='MAIN' for l in c.wallet['lots']))
        self.assertTrue(any(l['current_pool']=='ACTIVATION' for l in c.wallet['lots']))
        c.step(frame('2024-01-05',(False,True)),frame('2024-01-08'))
        retained=[l for l in c.wallet['lots'] if l['accepted']['identity']==original_act['1102']['identity']]
        self.assertTrue(retained)
        self.assertEqual(retained[0]['accepted'],original_act['1102'])
        self.assertEqual(retained[0]['current_pool'],'MAIN')
        self.assertTrue(any(e['accepted_identity_preserved']==original_act['1102']['identity'] for e in c.promotion_events))
        self.assertEqual(c.daily[-1]['refill_admission_phase'],'HELD_MAIN_AND_PROMOTION_ONLY')

    def test_literal_refill_comparator_remains_cold_cash(self):
        c=chain(ReplayChain);c.cell['main']='refill';c.cell.pop('admission_policy')
        self.initial(c)
        self.assertEqual(c.wallet['lots'],[])
        self.assertEqual(c.wallet['cash'],1_000_000.)
        self.assertFalse(c.daily[-1]['true_main_empty'])

    def test_mismatched_clock_and_admission_policy_rejected(self):
        c=chain()
        for field,value in [('main','refill'),('native_exit_clock','EARLY_OPEN'),('admission_policy','UNKNOWN')]:
            cell=copy.deepcopy(c.cell);cell[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):
                SeedRefillChain(cell,c.records,c.events,c.book_bindings,cost_bps=10.)
        records=copy.deepcopy(c.records);next(iter(records.values())).pop('exit_clock_definition')
        with self.assertRaises(ValueError):SeedRefillChain(c.cell,records,c.events,c.book_bindings,cost_bps=10.)

    def test_2026_rejected_before_preview_or_wallet_effect(self):
        seeded=chain();self.initial(seeded);before=copy.deepcopy(seeded.wallet)
        with self.assertRaises(ValueError):seeded.step(frame('2025-12-31'),frame('2026-01-02'))
        self.assertEqual(seeded.wallet,before)

    def test_admission_filter_cannot_normalize_invalid_source_flag(self):
        for value in [1,'True','False',None]:
            c=chain();self.initial(c);before=copy.deepcopy(c.wallet)
            d=frame('2024-01-03',(False,True));d['main_entry_eligible']=pd.Series([False,value],dtype=object)
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'literal booleans'):
                c.step(d,frame('2024-01-04'))
            self.assertEqual(c.wallet,before)

    def test_mixed_source_dates_rejected_before_preview(self):
        for side in ['decision','execution']:
            c=chain();self.initial(c);before=copy.deepcopy(c.wallet)
            d=frame('2024-01-03',(False,True));e=frame('2024-01-04')
            (d if side=='decision' else e).loc[1,'date']=pd.Timestamp('2026-01-02')
            with self.subTest(side=side),self.assertRaisesRegex(ValueError,'exact decision/open date'):
                c.step(d,e)
            self.assertEqual(c.wallet,before)

if __name__=='__main__':unittest.main()
