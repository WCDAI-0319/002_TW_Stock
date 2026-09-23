import unittest
import pandas as pd

from CODE.research.run_job2_block_g_portfolio_nav import (
    bounded_add_on_notional,
    is_next_observable_session,
    yearly_reset_trades_for_year,
)
class RepeatAddOnBoundsTests(unittest.TestCase):
 def test_ceiling_prevents_leverage_or_code_overweight(self):
  self.assertEqual(bounded_add_on_notional(requested=500,current_code_notional=900,nav_open=10000,per_code_ceiling=.1),100)
 def test_no_headroom_means_no_add(self):
  self.assertEqual(bounded_add_on_notional(requested=10,current_code_notional=1000,nav_open=10000,per_code_ceiling=.1),0)

 def test_cross_year_first_observable_open_is_valid_execution(self):
  observed = pd.DatetimeIndex([pd.Timestamp('2020-01-02'), pd.Timestamp('2020-01-03')])
  self.assertTrue(is_next_observable_session(observed, pd.Timestamp('2019-12-31'), pd.Timestamp('2020-01-02')))

 def test_exit_overlay_cannot_turn_cross_year_identity_into_yearly_reset_entry(self):
  trades = pd.DataFrame({
   'entry_date': pd.to_datetime(['2025-12-20']),
   'exit_date': pd.to_datetime(['2025-12-24']),
   'yearly_reset_eligibility_exit_date': pd.to_datetime(['2026-01-05']),
  })
  self.assertTrue(yearly_reset_trades_for_year(trades, 2025).empty)
if __name__=='__main__':unittest.main()
