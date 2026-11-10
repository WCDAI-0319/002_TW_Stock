import unittest
from decimal import Decimal as D
from types import SimpleNamespace

from CODE.job5.native_v5_t2_material_reconciliation import MaterialRights


class MaterialReplayTests(unittest.TestCase):
    def test_3071_replacement_and_refund_have_separate_state(self):
        book = MaterialRights()
        day, code = "2017-11-27", "3071"
        lot = {"lot_id": "original", "quantity": 3425.63417923783, "accepted": {"code": code}}
        chain = SimpleNamespace(wallet={"cash": 1000., "lots": [lot]}, _wallet_hash=lambda: "same")
        book.capital_events[day] = [{"date": day, "code": code,
            "detail": {"ratio": ".85018", "refund_per_old_share": "1.4982"}}]
        book.apply_capital_events(day, chain)
        key = day+"/"+code+"/CAPITAL"
        self.assertEqual(lot["quantity"], 2912)
        self.assertEqual(lot["lot_id"], "original")
        self.assertEqual(book.pending[key]["fractional_units"], D(".4056665044183094"))
        self.assertIsNone(book.pending[key]["cash"])
        self.assertEqual(book.pending[key+"/REFUND"]["cash"], D("5132.285127334116906"))
        self.assertEqual(chain.wallet["cash"], 1000.)

    def test_dynamic_paid_lots_keep_recognized_arm_quantities_and_promotion(self):
        book = MaterialRights()
        identity = {"code": "2027"}
        lot = {"lot_id": "activation", "quantity": 500., "accepted": identity, "cost_basis": 35}
        chain = SimpleNamespace(wallet={"lots": [lot]}, promotions={"activation": "MAIN"},
            marks={"2027": 46.}, mark_dates={"2027": "2018-09-06"}, _wallet_hash=lambda: "same")
        term = {"kind": "PAID_SUBSCRIPTION", "ratio": ".2", "strike": "42",
                "certificate_listing": "2018-10-18", "through": "2018-10-01"}
        book.recognize("2018-08-24", "2027", term, chain)
        book.options["2027"]["paid"] = True
        lot["quantity"] = 5
        book.close("2018-10-18", chain, None)
        allocation, promotion = book.lineage[0]
        self.assertEqual(allocation["quantity"], 100)
        self.assertEqual(promotion, "MAIN")
        self.assertEqual(allocation["cost_basis"], 42.)
        self.assertEqual(len(chain.wallet["lots"]), 1)
