import unittest
from CODE.research.run_job2_block_g_portfolio_nav import bounded_add_on_notional
class RepeatAddOnBoundsTests(unittest.TestCase):
 def test_ceiling_prevents_leverage_or_code_overweight(self):
  self.assertEqual(bounded_add_on_notional(requested=500,current_code_notional=900,nav_open=10000,per_code_ceiling=.1),100)
 def test_no_headroom_means_no_add(self):
  self.assertEqual(bounded_add_on_notional(requested=10,current_code_notional=1000,nav_open=10000,per_code_ceiling=.1),0)
if __name__=='__main__':unittest.main()
