import unittest
from decimal import Decimal as D

from CODE.job5.native_v5_t2_only import Funding, funded_rebalance
from CODE.research.job4_rotation_execution import rebalance_wallet, new_wallet
import pandas as pd


def fixture():
    rows = [dict(code=code, target_weight=.4, tradable=True, target_pool="MAIN",
                 reason="NEW_ENTRY", causal_facts=[], routing_cause="fixture")
            for code in ("3002", "3001")]
    identities = {r["code"]: dict(identity=r["code"], code=r["code"],
        signal_date="2017-03-13", accepted_entry_date="2017-03-14", entry_tier="fixture",
        repeat_key=r["code"], origin_pool="MAIN", source_path="fixture", source_sha256="0"*64,
        lifecycle_rule="fixture") for r in rows}
    return (new_wallet(10000), pd.DataFrame(rows), {"3001": 13., "3002": 11.}), dict(
        cap=.8, decision_date="2017-03-13", execution_date="2017-03-14", next_session="2017-03-14",
        accepted_identities=identities, cost_bps=35.)


class NativeV5Funding(unittest.TestCase):
    def test_off_switch_exact_and_priority(self):
        args, kwargs = fixture()
        native = rebalance_wallet(*args, **kwargs)
        self.assertEqual(funded_rebalance(None)(*args, **kwargs), native)
        f = Funding(D(5000))
        f.open("2017-03-14", "2017-03-16")
        changed = funded_rebalance(f)(*args, **kwargs)
        self.assertEqual([r["code"] for r in changed["actions"]], ["3001","3002"])
        self.assertEqual(changed["actions"][0], native["actions"][0])
        self.assertGreater(changed["actions"][1]["delta_quantity"], 0)
        self.assertLess(changed["actions"][1]["delta_quantity"], native["actions"][1]["delta_quantity"])
        self.assertEqual(f.orders[1]["status"], "CAPPED")
        self.assertLessEqual(sum(D(r["reserved"]) for r in f.orders), D(5000))

    def test_prior_confirmed_cut_and_posting(self):
        f = Funding(D(0))
        f.pending["2017-03-17"] = (D(100), D(0))
        self.assertEqual(f.open("2017-03-14", "2017-03-16"), D(0))
        self.assertEqual(f.clip("3001", 20., .0035, 11.), 0.)
        self.assertEqual(f.orders[-1]["status"], "SKIPPED")
        self.assertEqual(f.open("2017-03-15", "2017-03-17"), D(100))
        f.close("2017-03-15", [], D(100))
        self.assertEqual(f.bank, D(0))
        f.open("2017-03-17", "2017-03-21")
        f.close("2017-03-17", [], D(100))
        self.assertEqual(f.bank, D(100))
        self.assertFalse(f.pending)

    def test_funding_dust_does_not_create_native_lot(self):
        args, kwargs = fixture()
        f = Funding(D("0.000000000001"))
        f.open("2017-03-14", "2017-03-16")
        result = funded_rebalance(f)(*args, **kwargs)
        self.assertFalse(result["wallet"]["lots"])
        self.assertEqual([r["status"] for r in f.orders], ["SKIPPED", "SKIPPED"])
