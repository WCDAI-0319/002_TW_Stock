import unittest
from decimal import Decimal as D
from types import SimpleNamespace

from CODE.job5.native_v5_t2_paired_fullwindow import Rights
from CODE.job5.native_v5_t2_proxy_fullwindow import CLAIM, apply_2049


class ProxyCashClockTest(unittest.TestCase):
    def test_proxy_preserves_ordinary_clock_and_only_changes_residual_clock(self):
        ordinary, credit = "2017-08-31", "2017-09-20"
        books = {arm: SimpleNamespace(open={CLAIM: dict(fraction=D(amount),
                   fraction_pay=None, pay=ordinary, delivery=credit, fraction_boundary=ordinary)})
                 for arm,amount in (("legacy",0), ("t2",9))}
        policy = dict(stock_credit_and_proxy_cash=credit, ordinary_cash=ordinary)
        apply_2049(books, policy)
        for arm,amount in (("legacy",0), ("t2",9)):
            row = books[arm].open[CLAIM]
            self.assertEqual(row, dict(fraction=D(amount), fraction_pay=credit, pay=ordinary,
                                      delivery=credit, fraction_boundary=None))


    def test_compound_terms_recognize_both_dividends_and_the_subscription(self):
        day = "2018-08-24"
        lot = dict(lot_id="base", quantity=2210.9670593, accepted={"code": "2027"})
        chain = SimpleNamespace(wallet={"lots": [lot]}, promotions={})
        term = dict(cash=".8", stock=".04", face="10", pay="2018-09-27", delivery="2018-09-27",
                    subscription=dict(kind="PAID_SUBSCRIPTION", ratio=".19821302280", strike="42"))
        book = Rights()
        book.recognize(day, "2027", term, chain)
        row = book.open[day + "/2027"]
        self.assertEqual((row["cash"], row["shares"], row["fraction"]), (D(1768), 88, D(4)))
        self.assertEqual(book.options["2027"]["units"], 438)
        self.assertEqual([row["kind"] for row in book.journal], ["OPTION_RECOGNIZE", "RECOGNIZE"])

    def test_a_confirmed_halt_only_waives_the_quote_requirement_for_paid_claims(self):
        day, code = "2018-10-02", "2027"
        book = Rights()
        book.options[code] = dict(term=dict(through="2018-10-08", certificate_listing="2018-10-18"),
                                  units=438, paid=True)
        self.assertEqual(book.boundary(day, {}, {})["reason"], "NO_CURRENT_OPTION_MARK")
        self.assertIsNone(book.boundary(day, {}, {}, {(day, code)}))
        book.options[code]["paid"] = False
        self.assertEqual(book.boundary(day, {}, {}, {(day, code)})["reason"], "NO_CURRENT_OPTION_MARK")
