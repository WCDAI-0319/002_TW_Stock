import unittest
from math import prod

from CODE.job5.v5_benchmark_gap_attribution import link_effects, stock_terms, trade_amount


class BenchmarkGapAttributionTests(unittest.TestCase):
    def test_partially_sold_prior_position_and_new_buy_both_mark_to_close(self):
        sell = {"code":"A","delta_quantity":-3,"notional":33,"price":11,"fees":.1155,"reason":"EXIT"}
        buy = {"code":"A","direction":"BUY","delta_quantity":2,"notional":22,"price":11,"fees":.077,"reason":"ADD"}
        self.assertEqual(trade_amount(sell),(-3,11,33))
        actual = stock_terms(10,10,9,12,[sell,buy],12,False)
        self.assertEqual(actual["carried"],20)
        self.assertEqual(actual["timing"],{"exit":-3,"add":2})
        self.assertEqual(actual["unobservable"],0)

    def test_unknown_quote_and_corporate_conversion_have_distinct_bridges(self):
        sold={"code":"A","quantity":10,"notional":90,"price":9,"fees":.315,"reason":"EXIT"}
        unresolved=stock_terms(10,10,0,0,[sold],None,False)
        self.assertEqual(unresolved["unobservable"],-10)
        conversion=stock_terms(10,10,5,20,[],20,True)
        self.assertEqual(conversion["corporate"],0)
        self.assertIsNone(conversion["timing"])

    def test_retained_qty_must_reconcile_on_a_regular_quoted_day(self):
        with self.assertRaisesRegex(ValueError,"quantity"):
            stock_terms(2,5,3,5,[],5,False)

    def test_arithmetic_link_and_both_orders_close_annual_compounding(self):
        a=[.05,-.03,.02,.04]; b=[-.01,.02,.02,.01]
        sources=[{"exposure":.5*(x-y),"holding":.5*(x-y)} for x,y in zip(a,b)]
        results=link_effects(a,b,sources)
        expected=prod(1+r for r in a)-prod(1+r for r in b)
        for row in results.values():
            self.assertAlmostEqual(sum(row.values()),expected,places=14)


if __name__=="__main__":
    unittest.main()
