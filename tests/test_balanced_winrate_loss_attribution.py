import unittest
from collections import Counter
from pathlib import Path
from importlib.util import find_spec
from types import SimpleNamespace
from unittest.mock import patch
from decimal import Decimal as D
from CODE.job5.balanced_winrate_loss_attribution import (
    VOLUME, cohort, components, window_path, decision_state, entry_changes, read_volume_policy, volume_flags,
)
from CODE.job5.balanced_strategy_frontier import CAPACITY_CONFLICT


def fill(direction, qty, price, reason):
    gross = D(qty) * D(price)
    return dict(direction=direction, delta_quantity=D(qty) if direction == 'BUY' else -D(qty),
                price=D(price), notional=gross, fees=gross * D('.0035'), reason=reason)


class AttributionTests(unittest.TestCase):
    def test_exact_price_bridge_includes_partial_sell_and_fees(self):
        trades = [fill('BUY', 2, 10, 'NEW_ENTRY'), fill('BUY', 3, 12, 'ADD'),
                  fill('SELL', 2, 13, 'G_REDUCTION'), fill('SELL', 3, 15, 'EXIT')]
        result = components(trades, D('14.5555'), corporate=False)
        self.assertEqual(result['entry_price_carry'], D(10))
        self.assertEqual(result['later_buy_price_carry'], D(9))
        self.assertEqual(result['earlier_sell_price_timing'], D(-4))
        self.assertEqual(result['fees'], D('-.4445'))
        self.assertEqual(result['net'], D('14.5555'))

    def test_corporate_quantity_event_stays_in_explicit_residual(self):
        trades = [fill('BUY', 2, 10, 'NEW_ENTRY'), fill('SELL', 1, 17, 'EXIT')]
        result = components(trades, D('1.8705'), corporate=True)
        self.assertIsNone(result['entry_price_carry'])
        self.assertEqual(result['trade_before_fees'], D(-3))
        self.assertEqual(result['rights_and_transfers'], D(5))

    def test_unknowns_stay_in_win_denominator_and_split_is_by_entry(self):
        records = [dict(net=5, unknown=[], nonnegative_gaps=[], first='2021-12-30', last='2022-01-05'),
                   dict(net=5, unknown=['cash'], nonnegative_gaps=[], first='2022-01-03', last='2022-01-05'),
                   dict(net=5, unknown=['cash'], nonnegative_gaps=['cash'], first='2022-02-03', last='2022-02-05')]
        stats = cohort(records[1:])
        self.assertEqual((stats['completed'], stats['wins'], stats['unknown'], stats['lower'], stats['upper']),
                         (2, 1, 1, .5, 1.))

    def test_flagged_entry_and_cash_control_withhold_identical_planned_budget(self):
        original = {"2344": .05, "2330": .10, "2002": .05}
        flag = {"2344", "not_eligible"}
        filtered = entry_changes(original, flag, match_cash=False)
        cash_control = entry_changes(original, flag, match_cash=True)
        self.assertEqual(filtered, {"2344": 0.})
        self.assertAlmostEqual(sum(filtered.get(k, v) for k, v in original.items()), sum(cash_control.values()))
        self.assertTrue(all(weight > 0 for weight in cash_control.values()))
        self.assertEqual(entry_changes(original, set(), match_cash=True), {})

    def test_capacity_fallback_rolls_back_funding_and_records_only_accepted_attempt(self):
        policy_class = read_volume_policy({})
        # Exercise the transaction seam without loading the unrelated cooldown engine.
        policy = policy_class.__new__(policy_class)
        policy.label = VOLUME
        policy.cooldown = None
        policy.counts = Counter()
        policy.records = []
        funding = SimpleNamespace(remaining=D(100), orders=[])
        attempted_bands = []

        def native(wallet, targets, prices, **parameters):
            attempted_bands.append(parameters["no_trade_band_bps"])
            self.assertEqual((funding.remaining, funding.orders), (D(100), []))
            funding.remaining -= D(25)
            funding.orders.append("purchase")
            if parameters["no_trade_band_bps"]:
                raise ValueError(CAPACITY_CONFLICT)
            return "filled"

        with patch.object(policy, "preview", return_value=({}, {"flagged_count": 0, "withheld": 0})):
            result, receipt = policy.execute(None, {}, native, funding, {}, None, {}, no_trade_band_bps=10.)
        policy.commit("2024-01-02", receipt, [])
        self.assertEqual((result, attempted_bands), ("filled", [10., 0.]))
        self.assertEqual((funding.remaining, funding.orders), (D(75), ["purchase"]))
        self.assertEqual(policy.counts["capacity_zero_band_fallback"], 1)

    @unittest.skipUnless(find_spec("pandas"), "Native opportunity-book integration requires research dependencies")
    def test_volume_signal_requires_next_open_and_never_filters_held_or_mandatory_targets(self):
        import pandas as pd

        records = pd.DataFrame({
            "date": pd.to_datetime(["2017-01-03"] * 4),
            "earliest_executable_date": pd.to_datetime(["2017-01-04", "2017-01-03", "2017-01-04", None]),
            "code": ["2330", "2344", "2303", "2308"],
            "volume_ratio_5_20": [.8, .8, float("nan"), .9],
        })
        with patch("CODE.research.job4_opportunity_book.load_book",
                   side_effect=[records, *[records.iloc[:0]] * 8]):
            observed = volume_flags(Path("."), ["2017-01-03", "2017-01-04"])
        self.assertEqual(dict(observed), {"2017-01-03": {"2330"}})

        flags = {"2017-01-03": {"2330", "2344", "2303", "2308", "2412"}}
        order_plan = pd.DataFrame([
            {"code": code, "reason": reason, "tradable": True, "target_weight": .05}
            for code, reason in zip(["2330", "2344", "2303", "2308", "2412", "3008"],
                                    ["NEW_ENTRY", "G_REDUCTION", "EXIT", "ADD", "NEW_ENTRY", "NEW_ENTRY"],
                                    strict=True)
        ])
        policy = read_volume_policy(flags)(VOLUME)
        parameters = {"decision_date": pd.Timestamp("2017-01-03")}
        with patch("CODE.job5.native_v5_t2_only.wallet_quantities", return_value={"2412": 100}):
            changed, receipt = policy.preview(None, {}, None, None, {}, order_plan, {}, parameters)
        self.assertEqual(changed, {"2330": 0.})
        self.assertEqual(receipt["flagged_count"], 1)

    def test_window_drawdown_uses_carried_start_and_candidate_unknown_is_pass_through(self):
        self.assertAlmostEqual(window_path([100, 80, 96], 4)['mdd'], -.2)
        self.assertEqual(decision_state({'ret10': float('nan')}, 1.)['ret10_direction'], 'unknown')
        self.assertEqual(decision_state({'ret10': -0.01}, .5)['ret10_direction'], 'nonpositive')


if __name__ == '__main__':
    unittest.main()
