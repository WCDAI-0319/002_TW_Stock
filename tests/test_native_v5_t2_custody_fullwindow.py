import unittest
from decimal import Decimal as D
from types import SimpleNamespace

from CODE.job5.native_v5_t2_custody_fullwindow import CREDIT, CONVERSION, CustodyRights


class CustodyRightsTest(unittest.TestCase):
    def setUp(self):
        self.lot = dict(lot_id="source", quantity=100.5, accepted={"code": "2027"})
        self.chain = SimpleNamespace(wallet={"cash": 1000., "lots": [self.lot]},
                                     marks={"2027": 46.}, mark_dates={"2027": "2018-10-17"},
                                     promotions={}, _wallet_hash=lambda: "wallet")
        self.book = CustodyRights()
        self.funding = SimpleNamespace(bank=D(1000))

    def test_certificate_is_valued_but_spendable_only_after_trading(self):
        self.book.options["2027"] = dict(units=438, paid=True, original_2027=True,
                                         term=dict(certificate_listing=CREDIT, through="2018-10-08"))
        self.book.lineage = [(dict(self.lot, lot_id="source::PAID_RIGHT", quantity=438.), None)]
        self.assertEqual(self.book.close(CREDIT, self.chain, self.funding),
                         (D(0), {}, D(0), D(20148)))
        self.assertTrue(self.book.restricted_daily[-1]["stale"])
        self.assertEqual(self.chain.wallet["lots"], [self.lot])
        self.assertEqual(self.book.close(CONVERSION, self.chain, self.funding),
                         (D(0), {"2027": 438}, D(0), D(0)))
        self.assertEqual(self.book.close("2018-11-09", self.chain, self.funding),
                         (D(0), {}, D(0), D(0)))
        self.assertEqual([lot["lot_id"] for lot in self.chain.wallet["lots"]],
                         ["source", "source::PAID_RIGHT"])
        self.assertEqual(self.funding.bank, D(1000))

    def test_missing_terms_preserve_claims_without_creating_cash_or_stock(self):
        event = {"cash_rate": " 1.25 ", "free_per_1000": " 40 "}
        self.book.recognize_missing(CREDIT, "2027", event, self.chain)
        self.assertEqual(self.book.close(CREDIT, self.chain, self.funding),
                         (D(0), {}, D(125), D(184)))
        self.assertTrue(self.book.restricted_daily[-1]["unvalued"])
        self.assertEqual(self.funding.bank, D(1000))
        self.assertEqual(self.chain.wallet["lots"], [self.lot])
        self.chain.marks.clear()
        self.assertEqual(self.book.close(CONVERSION, self.chain, self.funding),
                         (D(0), {}, D(125), D(0)))
        self.assertIsNone(self.book.restricted_daily[-1]["value"])

    def test_unknown_ownership_terms_have_null_amounts(self):
        self.book.recognize_missing(CREDIT, "2027", {"cash_rate": "0"}, self.chain)
        self.book.close(CREDIT, self.chain, self.funding)
        row = self.book.restricted_daily[-1]
        self.assertIsNone(row["cash_claim"])
        self.assertIsNone(row["units"])
        self.assertIsNone(row["value"])
        self.assertTrue(row["unvalued"])

    def test_supported_stock_releases_and_unknown_fraction_stays_separate(self):
        term = dict(cash="0", stock=".123", face="10", pay=None, delivery=CONVERSION,
                    custody_partial=True, restricted_cash_rate=None, restricted_stock_ratio=None,
                    fraction_treatment="UNVERIFIED_NO_CASH_OR_DELIVERY")
        self.book.recognize(CREDIT, "2027", term, self.chain)
        self.assertEqual(self.book.pending[CREDIT+"/2027/RESTRICTED"]["fractional_units"], D(".3615"))
        self.assertEqual(self.book.close(CONVERSION, self.chain, self.funding),
                         (D(0), {"2027": 12}, D(0), D(0)))
        self.assertEqual(self.funding.bank, D(1000))

    def test_capital_conversion_preserves_lineage_and_excludes_fraction_from_cash(self):
        self.book.capital_events[CONVERSION] = [dict(code="2027", detail=dict(
            ratio=".36", refund_per_old_share="0"))]
        self.book.apply_capital_events(CONVERSION, self.chain)
        self.assertEqual(self.lot["quantity"], 36)
        self.assertEqual(self.lot["lot_id"], "source")
        self.assertEqual(self.book.pending[CONVERSION+"/2027/CAPITAL"]["fractional_units"], D(".18"))
        self.assertEqual(self.book.close(CONVERSION, self.chain, self.funding),
                         (D(0), {}, D(0), D(0)))
        self.assertEqual(self.funding.bank, D(1000))
