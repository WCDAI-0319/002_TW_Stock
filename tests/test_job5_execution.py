import unittest
from decimal import Decimal
from pathlib import Path

from tools.job_authority import markdown_contract


ROOT = Path(__file__).resolve().parents[1]


class Job5ExecutionTests(unittest.TestCase):
    def setUp(self):
        from CODE.job5.execution import ExecutionPolicy, Order, plan_tickets, observe_tickets

        spec = markdown_contract(ROOT/'CENTRAL/SPEC.md', 'project-governance')
        self.policy = ExecutionPolicy.from_spec(spec, 'JOB5')
        self.Order = Order
        self.plan = plan_tickets
        self.observe = observe_tickets

    def order(self, symbol, quantity=1000, side='SELL', forced=False, price='10', blocked=None):
        return self.Order(symbol, side, quantity, Decimal(price) if price is not None else None, 1000, forced, **(
            {'preopen_block_reason': blocked} if blocked else {}))

    def test_split_lots_etf_and_unfilled_tickets_all_count(self):
        plan = self.plan(self.policy, [self.order('0050', 1101), self.order('2330', side='BUY')], Decimal('20000'))
        self.assertEqual([('0050', 'ROUND', 1000), ('0050', 'ODD', 101), ('2330', 'ROUND', 1000)],
                         [(t.symbol, t.lot, t.shares) for t in plan.tickets])
        result = self.observe(plan, {0: 1000, 1: 0, 2: 0})
        self.assertEqual(3, result['submitted_tickets'])
        self.assertEqual(2, result['unfilled_tickets'])
        with self.assertRaises(ValueError):
            self.observe(plan, {0: 1000, 2: 0})

    def test_g_priority_over_target_and_market_unfillability(self):
        requests = [self.order('ordinary', side='BUY')]
        requests += [self.order(str(i), forced=True) for i in range(16)]
        plan = self.plan(self.policy, requests, Decimal('1000000'))
        self.assertEqual(16, len(plan.tickets))
        self.assertTrue(all(t.forced for t in plan.tickets))
        market_block = self.observe(plan, {**{i: 1000 for i in range(15)}, 15: 0})
        self.assertFalse(market_block['cap_research_required'])
        self.assertEqual(1, market_block['market_unfilled_g_tickets'])
        bottleneck = self.observe(plan, {i: 1000 for i in range(16)})
        self.assertTrue(bottleneck['cap_research_required'])
        self.assertEqual([15], bottleneck['fillable_g_tickets_beyond_target'])

    def test_target_uses_confirmed_buying_power_and_single_fee(self):
        requests = [self.order('sell'), self.order('buy', side='BUY')]
        self.assertEqual(1, len(self.plan(self.policy, requests, Decimal('10000')).tickets))
        funded = self.plan(self.policy, requests, Decimal('10035'))
        self.assertEqual(2, len(funded.tickets))
        self.assertEqual(Decimal('10035'), funded.reserved_buying_power)
        self.assertEqual(Decimal('35'), self.policy.fee(Decimal('10000')))
        self.assertFalse(self.observe(funded, {0: 1000, 1: 1000})['cap_research_required'])

    def test_study_limits_require_observed_fillable_overflow(self):
        from CODE.job5.execution import ticket_study_limits

        orders = [self.order(str(i), forced=True) for i in range(17)]
        plan = self.plan(self.policy, orders, Decimal(0))
        no_fill = {i: 1000 if i < 15 else 0 for i in range(17)}
        self.assertEqual((15,), ticket_study_limits(self.policy, [(plan, no_fill)]))
        observations = [(plan, {i: 1000 if i < n else 0 for i in range(17)}) for n in (16, 17)]
        self.assertEqual((15, 16, 17), ticket_study_limits(self.policy, observations))
        with self.assertRaises(ValueError):
            self.plan(self.policy, orders, Decimal(0), ticket_limit=16)
        with self.assertRaises(ValueError):
            self.plan(self.policy, orders, Decimal(0), ticket_limit=18, study_observations=observations)
        with self.assertRaises(ValueError):
            self.plan(self.policy, orders, Decimal(0), unlimited_diagnostic=True,
                      study_observations=[(plan, no_fill)])
        supported = self.plan(self.policy, orders, Decimal(0), ticket_limit=16, study_observations=observations)
        self.assertEqual(16, supported.reference_limit)

    def test_funded_buy_waits_for_mandatory_retreat(self):
        plan = self.plan(self.policy, [self.order('buy', side='BUY'), self.order('exit', forced=True)], Decimal('100000'))
        self.assertEqual(['exit'], [t.symbol for t in plan.tickets])
        self.assertEqual('G_EXIT_PRIORITY', plan.deferred[0][1])
        self.assertEqual(1, self.observe(plan, {0: 0})['market_unfilled_g_tickets'])

    def test_unsubmittable_and_partial_mandatory_tickets_are_distinct(self):
        plan = self.plan(self.policy, [self.order('halted', forced=True, blocked='NO_PRICE', price=None),
                                      self.order('partial', 2000, forced=True),
                                      self.order('buy', side='BUY', blocked='NO_PRICE', price=None)], Decimal(0))
        outcome = self.observe(plan, {0: 1000})
        self.assertEqual(2, outcome['required_g_tickets'])
        self.assertEqual(1, outcome['submitted_g_tickets'])
        self.assertEqual(1, outcome['unsubmitted_g_tickets'])
        self.assertEqual(1, outcome['partially_filled_g_tickets'])
        self.assertEqual(0, outcome['market_unfilled_g_tickets'])
        self.assertFalse(outcome['cap_research_required'])
        self.assertEqual(['NO_PRICE', 'NO_PRICE'], [reason for _, reason in plan.deferred])
        with self.assertRaises(ValueError):
            self.order('unblocked', forced=True, price=None)
