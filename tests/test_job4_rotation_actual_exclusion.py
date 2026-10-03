import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));from CODE.research import job4_rotation_actual_exclusion as study
class ActualExclusionTests(unittest.TestCase):
 def make(self,d,metric):
  path=Path(d)/study.common.STUDIES['exclusion']['report'];path.parent.mkdir(parents=True);report={'state':'COMPLETE','sessions':2194,'compared_cases':1,'completed_cases':1,'failures':[],'metrics':{'case::COST_10':metric}};path.write_text(json.dumps(report));return path
 def test_actual_context_overrides_generic_no_removal_flag_only(self):
  with tempfile.TemporaryDirectory() as d:
   before={'actual_removal_replay':True,'exclusion_codes':['2344'],'largest_contributor_removal_replay_performed':False,'terminal_wealth':2e6};path=self.make(d,before)
   with patch.object(study.common,'run_study',return_value={}):out=study.run_exclusion(d)
   self.assertTrue(out['metrics']['case::COST_10']['largest_contributor_removal_replay_performed']);self.assertEqual(out['metrics']['case::COST_10']['terminal_wealth'],2e6);self.assertEqual(set(out['metrics']['case::COST_10']),set(before));self.assertTrue(json.loads(path.read_text())['metrics']['case::COST_10']['actual_removal_replay'])
 def test_empty_or_non_removal_context_rejects_and_preserves_source_output(self):
  for m in [{'actual_removal_replay':False,'exclusion_codes':['2344']},{'actual_removal_replay':True,'exclusion_codes':[]}]:
   with tempfile.TemporaryDirectory() as d:
    path=self.make(d,m);raw=path.read_bytes()
    with patch.object(study.common,'run_study',return_value={}):
     with self.assertRaisesRegex(ValueError,'actual nonempty'):study.run_exclusion(d)
    self.assertEqual(path.read_bytes(),raw)
 def test_original_source_or_existing_evidence_guard_propagates(self):
  with patch.object(study.common,'run_study',side_effect=ValueError('canonical evidence already exists')):
   with self.assertRaisesRegex(ValueError,'canonical evidence'):study.run_exclusion(ROOT)
 def test_factory_bound_only_during_canonical_call_and_restored(self):
  with tempfile.TemporaryDirectory() as d:
   self.make(d,{'actual_removal_replay':True,'exclusion_codes':['2344']})
   def run(*args,**kwargs):
    self.assertIs(study.common.ReplayChain,study.exact_chain_owner);self.assertIs(study.common.make_chains,study.exact_make_chains);return {}
   with patch.object(study.common,'run_study',side_effect=run):study.run_exclusion(d)
   self.assertIs(study.common.ReplayChain,study.CanonicalReplayChain)
 def test_exact_band_factory_selects_existing_owner_unknown_policy_rejects(self):
  from CODE.research.job4_rotation_exit_clock import CLOCK
  base=dict(identity='DIAG',i2=False,repeat=False,concentration='broad',channel='none',main='hybrid',activation='off',band=10.,native_exit_clock=CLOCK)
  ordinary=study.exact_chain_owner(base,{}, {},{},cost_bps=10.,excluded_codes=['2344'])
  band=study.exact_chain_owner({**base,'g_band_policy':study.BAND_POLICY},{},{},{},cost_bps=10.,excluded_codes=['2344'])
  self.assertIsInstance(ordinary,study.CanonicalReplayChain);self.assertIsInstance(band,study.FeasibleBandChain);self.assertEqual(band.excluded,{'2344'})
  with self.assertRaisesRegex(ValueError,'unknown actual exclusion'):study.exact_chain_owner({**base,'g_band_policy':'relaxed'}, {},{}, {},cost_bps=10.)
 def test_factory_failure_restores_exact_canonical_owner(self):
  with patch.object(study.common,'run_study',side_effect=ValueError('source guard')):
   with self.assertRaisesRegex(ValueError,'source guard'):study.run_exclusion(ROOT)
  self.assertIs(study.common.ReplayChain,study.CanonicalReplayChain)
 def test_unknown_or_mixed_policy_rejects_before_canonical_factory(self):
  from CODE.research.job4_rotation_seed_refill import ADMISSION_POLICY
  for cell in [{'g_band_policy':'relaxed','admission_policy':ADMISSION_POLICY},{'g_band_policy':study.BAND_POLICY,'admission_policy':ADMISSION_POLICY}]:
   with patch.object(study,'CanonicalMakeChains') as factory:
    with self.assertRaisesRegex(ValueError,'unknown or mixed'):study.exact_make_chains([{'cell':cell}],{}, {},{})
    factory.assert_not_called()
 def test_original_make_chain_clock_and_cost_guards_preserved(self):
  from CODE.research.job4_rotation_exit_clock import CLOCK
  for cell,cost,error in [({'identity':'d','native_exit_clock':'future'},10.,'unknown admission'),({'identity':'d','native_exit_clock':CLOCK},11.,'undeclared cost')]:
   with self.assertRaisesRegex(ValueError,error):study.exact_make_chains([{'cell':cell,'cost_bps':cost}],{},{},{})
 def real_chains(self,only_excluded_witness=False):
  import copy
  from tests.test_job4_rotation_replay import observations,native
  from CODE.research.job4_rotation_replay import native_records
  from CODE.research.job4_rotation_exit_clock import CLOCK
  frames=[observations(d,2) for d in ['2024-01-02','2024-01-03','2024-01-04']]
  if only_excluded_witness:
   frames[0].loc[frames[0].code.eq('1102'),'main_entry_eligible']=False
  for f in frames[1:]:f['main_entry_eligible']=False
  frames[-1].loc[frames[-1].code.eq('1101'),'close']=20.
  rows=native([('2024-01-02','2024-01-03','2024-01-05',c) for c in (['1101'] if only_excluded_witness else ['1101','1102'])])
  records,events=native_records(rows,'DATA/native.csv','a'*64)
  cell=dict(identity='DIAGNOSTIC_ONLY',i2=False,repeat=False,concentration='broad',channel='none',main='fullmarket',activation='m70_i',hurdle=0.,band=0.,native_exit_clock=CLOCK)
  bindings={2024:('DATA/book.csv','b'*64)}
  chains=[study.exact_chain_owner(copy.deepcopy(cell),records,events,bindings,cost_bps=10.,excluded_codes=x) for x in [[],['1101']]]
  before=[f.copy(deep=True) for f in frames]
  for chain in chains:
   chain.start(frames[0])
   for previous,current in zip(frames,frames[1:]):chain.step(previous,current)
  for x,y in zip(frames,before):self.assertTrue(x.equals(y))
  return chains
 def test_real_wallet_exclusion_changes_funding_and_nav_preserves_other_name(self):
  baseline,removed=self.real_chains()
  self.assertTrue(any(a['code']=='1101' and a['direction']=='BUY' for a in baseline.actions))
  self.assertFalse(any(a['code']=='1101' for a in removed.actions))
  self.assertTrue(any(a['code']=='1102' and a['direction']=='BUY' for a in removed.actions))
  self.assertTrue(all(l['accepted']['code']!='1101' for l in removed.wallet['lots']))
  self.assertGreater(baseline.daily[-1]['nav'],removed.daily[-1]['nav'])
  self.assertTrue(all(r['cash']>=-1e-6 and r['holdings']<=15 for r in removed.daily))
 def test_removed_only_main_witness_does_not_manufacture_activation_empty_gate(self):
  baseline,removed=self.real_chains(only_excluded_witness=True)
  self.assertFalse(removed.daily[1]['true_main_empty'])
  self.assertEqual(removed.daily[1]['activation_fraction'],0.)
  self.assertEqual(removed.daily[1]['cash'],1_000_000.)
  self.assertFalse(any(a['execution_date']=='2024-01-03' for a in removed.actions))
  self.assertTrue(removed.daily[2]['true_main_empty'])
  self.assertTrue(any(a['execution_date']=='2024-01-04' and a['code']=='1102' for a in removed.actions))
if __name__=='__main__':unittest.main()
