import tempfile
import unittest
from pathlib import Path
import pandas as pd
from CODE.research.run_job4_corrective_research import restore_fmb, require_g_lock
from CODE.research.job4_corrective_policies import MarketIndex, profit_retirement, delay_entry, fixed_lifecycle, conditioned_back
from CODE.research.run_job4_target_weight_portfolio import replay_year_target_weight


class CorrectiveResearchTests(unittest.TestCase):
    def test_restoration_checks_identity_and_preserves_eligibility(self):
        base = pd.DataFrame({'code':['1234'], 'signal_date':[pd.Timestamp('2020-01-02')],
            'entry_date':[pd.Timestamp('2020-01-03')], 'exit_date':[pd.Timestamp('2020-01-09')],
            'yearly_reset_eligibility_exit_date':[pd.Timestamp('2020-01-09')], 'm_score':[1.]})
        saved=base.drop(columns='yearly_reset_eligibility_exit_date').copy()
        saved['exit_date']=pd.Timestamp('2020-01-06'); saved['m_score']=2.
        restored=restore_fmb(base,saved)
        self.assertEqual(restored.exit_date.iloc[0],pd.Timestamp('2020-01-06'))
        self.assertEqual(restored.yearly_reset_eligibility_exit_date.iloc[0],base.exit_date.iloc[0])
        saved['code']='9999'
        with self.assertRaises(ValueError): restore_fmb(base,saved)

    def test_downstream_requires_pinned_g_lock(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises((ValueError,FileNotFoundError)): require_g_lock(Path(root))

    def fixture(self):
        dates=pd.bdate_range('2020-01-02',periods=7)
        market=pd.DataFrame({'date':dates,'code':['1234']*7,'open':[100,100,120,135,140,135,140],
                             'close':[100,110,135,140,135,140,145]})
        trades=pd.DataFrame({'signal_date':[dates[0]],'entry_date':[dates[1]],'exit_date':[dates[6]],
            'yearly_reset_eligibility_exit_date':[dates[4]],'code':['1234'],'entry_price':[100.],
            'ret20_percentile':[.9],'m_score':[1.]})
        return dates,MarketIndex({2020:market}),trades

    def test_profit_close_trigger_sells_only_next_observed_open(self):
        dates,index,trades=self.fixture()
        g=pd.Series('YELLOW',index=dates)
        out=profit_retirement(trades,index,g,states={'YELLOW'},threshold=.3)
        self.assertEqual(out.exit_date.iloc[0],dates[3])
        self.assertEqual(out.exit_price.iloc[0],135.)
        unchanged=profit_retirement(trades,index,g,states={'GREEN'},threshold=.3)
        self.assertEqual(unchanged.exit_date.iloc[0],dates[6])

    def test_entry_delay_drops_expired_identity_and_preserves_signal(self):
        dates,index,trades=self.fixture()
        delayed=delay_entry(trades,index,pd.Series([True]),1)
        self.assertEqual(delayed.signal_date.iloc[0],dates[0])
        self.assertEqual(delayed.entry_date.iloc[0],dates[2])
        self.assertEqual(delayed.entry_delay_sessions.iloc[0],1)
        trades['exit_date']=dates[2]
        self.assertTrue(delay_entry(trades,index,pd.Series([True]),1).empty)

    def test_lifecycle_preserves_earlier_back_exit(self):
        dates,index,trades=self.fixture()
        back=trades.copy();back['exit_date']=dates[2]
        result=fixed_lifecycle(trades,back,index,pd.Series([True]),1)
        self.assertEqual(result.exit_date.iloc[0],dates[2])
        result=fixed_lifecycle(trades,trades,index,pd.Series([True]),1)
        self.assertEqual(result.exit_date.iloc[0],dates[5])

    def test_daily_sizing_ceiling_retains_cash_without_cap_violation(self):
        dates=pd.bdate_range('2020-01-02',periods=4)
        trades=pd.DataFrame({'code':['1234'],'signal_date':[dates[0]],'entry_date':[dates[1]],
                             'exit_date':[dates[3]],'m_score':[1.]})
        market=pd.DataFrame({'date':dates,'code':['1234']*4,'open':[100.]*4,'close':[100.]*4})
        nav,events,exposure,stats=replay_year_target_weight(trades,market,dict.fromkeys(dates,1.),dates,
            initial_capital=1000.,per_code_ceiling_by_date=dict.fromkeys(dates,.1))
        self.assertEqual(exposure.notional.tolist(),[100.,100.])
        self.assertEqual(nav.cash_close.tolist(),[1000.,900.,900.,1000.])
        self.assertTrue(stats['all_open_cap_invariants_pass'])

    def test_suspended_back_uses_entry_close_g_not_market_day_before_exit(self):
        base=pd.DataFrame({'entry_date':[pd.Timestamp('2025-02-04')],'exit_date':[pd.Timestamp('2025-02-20')]})
        fmb=base.copy();fmb['exit_date']=pd.Timestamp('2025-02-12')
        states=pd.Series(['ORANGE','GREEN'],index=pd.to_datetime(['2025-02-04','2025-02-11']))
        self.assertEqual(conditioned_back(base,fmb,states).exit_date.iloc[0],pd.Timestamp('2025-02-12'))


if __name__=='__main__': unittest.main()
