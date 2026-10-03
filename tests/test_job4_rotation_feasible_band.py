import copy,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from CODE.research.job4_rotation_feasible_band import guard_compatible_rebalance,BAND_POLICY,FeasibleBandChain
from CODE.research.job4_rotation_execution import rebalance_wallet,new_wallet
from tests.test_job4_rotation_execution import identity,targets
from CODE.research import job4_rotation_replay as replay
from CODE.research.job4_rotation_exit_clock import CLOCK,causal_exit_records
from tests.test_job4_rotation_replay import observations,native

class FeasibleBandTests(unittest.TestCase):
 def kwargs(self):
  return dict(cap=.5,decision_date='2020-01-02',execution_date='2020-01-03',next_session='2020-01-03',accepted_identities={'1000':identity('1000','ONE'),'2000':identity('2000','TWO')},cost_bps=10.)
 def wallet(self):
  return rebalance_wallet(new_wallet(1000.),targets(['1000'],[.2]),{'1000':100.},**self.kwargs())['wallet']
 def test_guard_conflict_uses_same_legal_unbanded_target_without_mutating_wallet(self):
  wallet=self.wallet();before=copy.deepcopy(wallet);v=targets(['1000','2000'],[.199,.301],reasons=['REPLACEMENT','NEW_ENTRY']);quotes={'1000':100.,'2000':100.}
  with self.assertRaisesRegex(ValueError,'routine band hides required G reduction'):rebalance_wallet(wallet,v,quotes,no_trade_band_bps=25.,**self.kwargs())
  expected=rebalance_wallet(wallet,v,quotes,no_trade_band_bps=0.,**self.kwargs());actual=guard_compatible_rebalance(wallet,v,quotes,band_policy=BAND_POLICY,no_trade_band_bps=25.,**self.kwargs())
  self.assertTrue(actual.pop('g_band_fallback'));self.assertEqual(actual,expected);self.assertEqual(wallet,before)
 def test_normal_legal_micro_band_remains_exact_original_result(self):
  wallet=self.wallet();v=targets(['1000'],[.2002],reasons=['ADD']);quotes={'1000':100.}
  expected=rebalance_wallet(wallet,v,quotes,no_trade_band_bps=25.,**self.kwargs());actual=guard_compatible_rebalance(wallet,v,quotes,band_policy=BAND_POLICY,no_trade_band_bps=25.,**self.kwargs())
  self.assertFalse(actual.pop('g_band_fallback'));self.assertEqual(actual,expected);self.assertEqual(actual['action_count'],0)
 def test_true_untradable_g_infeasibility_still_rejects(self):
  wallet=self.wallet();v=targets(['1000'],[.19],tradable=[False]);kw=self.kwargs();kw['cap']=.19
  with self.assertRaises(ValueError):guard_compatible_rebalance(wallet,v,{'1000':100.},band_policy=BAND_POLICY,no_trade_band_bps=25.,**kw)
 def test_actual_post_cost_locked_g_infeasibility_still_rejects_after_fallback(self):
  kw=self.kwargs();kw['cap']=.75;wallet=rebalance_wallet(new_wallet(1000.),targets(['1000','2000'],[.5,.25]),{'1000':100.,'2000':100.},**{**kw,'cost_bps':0.})['wallet'];before=copy.deepcopy(wallet)
  v=targets(['1000','2000'],[.5,0.],reasons=['MAINTAIN','EXIT'],tradable=[False,True]);kw['cap']=.5
  with self.assertRaisesRegex(ValueError,'post-cost G infeasible with locked holdings'):guard_compatible_rebalance(wallet,v,{'1000':100.,'2000':100.},band_policy=BAND_POLICY,no_trade_band_bps=25.,**kw)
  self.assertEqual(wallet,before)
 def test_bad_clock_cost_policy_and_target_guards_not_swallowed(self):
  wallet=self.wallet();v=targets(['1000'],[.2]);quotes={'1000':100.}
  for changed in [{'execution_date':'2020-01-02'},{'cost_bps':-1.},{'band_policy':'UNKNOWN'},{'cap':.1},{'no_trade_band_bps':-1.}]:
   kw={**self.kwargs(),'band_policy':BAND_POLICY,'no_trade_band_bps':25.,**changed}
   with self.subTest(changed=changed),self.assertRaises(ValueError):guard_compatible_rebalance(wallet,v,quotes,**kw)
 def test_native_exit_reason_remains_mandatory(self):
  wallet=self.wallet();v=targets(['1000'],[0.],reasons=['EXIT']);actual=guard_compatible_rebalance(wallet,v,{'1000':100.},band_policy=BAND_POLICY,no_trade_band_bps=1000.,**self.kwargs())
  self.assertFalse(actual['g_band_fallback']);self.assertEqual(actual['actual_holdings'],0);self.assertEqual(actual['actions'][0]['reason'],'EXIT')

class FeasibleBandReplayTests(unittest.TestCase):
 def chain(self,cls,first='2024-01-02',second='2024-01-03',third='2024-01-04',last='2024-01-20'):
  rows=native([(first,second,second,'1101'),(first,second,last,'1102'),(second,third,last,'1103')])
  records,events=replay.native_records(rows,'DATA/derived/fixture-native.csv.gz','a'*64)
  cell=dict(identity='separate-feasible-band-fixture',i2=False,repeat=False,concentration='broad',channel='none',main='fullmarket',activation='off',hurdle=0.,band=25.,native_exit_clock=CLOCK,g_band_policy=BAND_POLICY)
  return cls(cell,causal_exit_records(records),events,{2024:('DATA/derived/fixture2024.csv.gz','b'*64),2025:('DATA/derived/fixture2025.csv.gz','c'*64)},cost_bps=10.)
 def frame(self,date,flags):
  f=observations(date);f.main_entry_eligible=flags;f.G_deployable_cap=.5;return f
 def fund(self,c,first,second):
  a=self.frame(first,[True,True,False]);b=self.frame(second,[False,False,True]);c.start(a);band=c.cell['band'];c.cell['band']=0.;c.step(a,b);c.cell['band']=band;return b
 def target_builder(self,f,**params):
  result=self.original(f,**params);v=result['targets'];indices={code:i for i,code in enumerate(v.code)};i=indices['1102'];j=indices['1103']
  self.assertGreater(v.current_weight.iloc[i],.01)
  v['target_weight']=0.;v.loc[i,'target_weight']=v.current_weight.iloc[i]-.001;v.loc[j,'target_weight']=params['cap']-v.loc[i,'target_weight']
  v.loc[i,'reason']='REPLACEMENT';v.loc[j,'reason']='NEW_ENTRY';v.loc[[i,j],'target_pool']='MAIN';v['delta']=v.target_weight-v.current_weight
  return result
 def compare(self,first,second,third,last):
  self.original=replay.integrated_targets
  actual=self.chain(FeasibleBandChain,first,second,third,last);expected=self.chain(replay.ReplayChain,first,second,third,last)
  b=self.fund(actual,first,second);self.fund(expected,first,second);expected.cell['band']=0.;c=self.frame(third,[False,False,False])
  with patch('CODE.research.job4_rotation_replay.integrated_targets',side_effect=self.target_builder):
   expected.step(b,c);actual.step(b,c)
  for field in ['wallet','actions','known','history','promotions','promotion_events','carries','marks','mark_dates','last_wallet_hash']:
   self.assertEqual(getattr(actual,field),getattr(expected,field),field)
  daily=actual.daily[-1].copy();self.assertTrue(daily.pop('g_band_fallback'));self.assertEqual(daily.pop('declared_band_bps'),25.);self.assertEqual(daily,expected.daily[-1]);self.assertEqual(actual.cell['band'],25.)
  self.assertEqual(len([a for a in actual.actions if a['reason']=='EXIT' and a['execution_date']==third]),1)
  return actual
 def test_exact_native_exit_fees_actions_and_metadata_are_not_counted_twice(self):
  self.compare('2024-01-02','2024-01-03','2024-01-04','2024-01-20')
 def test_year_boundary_carry_is_not_appended_twice(self):
  c=self.compare('2024-12-30','2024-12-31','2025-01-02','2025-01-20');self.assertEqual(len(c.carries),1)
 def test_true_target_guard_propagates_with_declared_band_preserved(self):
  self.original=replay.integrated_targets;c=self.chain(FeasibleBandChain);b=self.fund(c,'2024-01-02','2024-01-03')
  def invalid(f,**params):
   r=self.original(f,**params);r['targets']['target_weight']=1.;return r
  with patch('CODE.research.job4_rotation_replay.integrated_targets',side_effect=invalid),self.assertRaisesRegex(ValueError,'target vector exceeds fixed G'):
   c.step(b,self.frame('2024-01-04',[False,False,False]))
  self.assertEqual(c.cell['band'],25.)
 def test_invalid_candidate_identity_clock_and_zero_band_reject(self):
  c=self.chain(FeasibleBandChain)
  for key,value in [('g_band_policy','OTHER'),('native_exit_clock','OPEN_LOOKAHEAD'),('band',0.),('band',True),('band',float('nan')),('band',float('inf')),('band',10000.),('admission_policy','UNKNOWN')]:
   with self.subTest(key=key),self.assertRaises(ValueError):FeasibleBandChain({**c.cell,key:value},c.records,c.events,c.book_bindings,cost_bps=10.)
  records=copy.deepcopy(c.records);next(iter(records.values()))['exit_clock_definition']='EARLY_OPEN'
  with self.assertRaisesRegex(ValueError,'already source-close-bound'):FeasibleBandChain(c.cell,records,c.events,c.book_bindings,cost_bps=10.)

if __name__=='__main__':unittest.main()
