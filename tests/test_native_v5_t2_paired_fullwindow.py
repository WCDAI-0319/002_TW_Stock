import gzip
import json
import unittest
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from CODE.job5.native_v5_t2_paired_fullwindow import Rights, claims, verify_positions


class SharedRightsPolicy(unittest.TestCase):
    def test_stock_and_cash_post_on_separate_dates(self):
        term = dict(cash=".2",stock=".18",face="10",pay="2017-08-08",delivery="2017-08-09")
        self.assertEqual(claims(D("731.41"),term),(D(146),131,D(6)))
        lot = dict(lot_id="native",quantity=731.41,accepted={"code":"4806"})
        wallet = {"cash":1000.,"lots":[lot]}
        chain = SimpleNamespace(wallet=wallet,marks={"4806":52.8},promotions={"native":"promoted"},
                                _wallet_hash=lambda:"wallet")
        funding = SimpleNamespace(bank=D(500))
        rights = Rights()
        rights.recognize("2017-06-30","4806",term,chain)
        paid, released, cash, stock = rights.close("2017-06-30",chain,funding)
        self.assertEqual((paid,released,cash,stock),(D(0),{},D(152),D("6916.8")))
        self.assertEqual(wallet["cash"],1000.)
        self.assertEqual(len(wallet["lots"]),1)
        self.assertEqual(rights.close("2017-08-08",chain,funding),(D(146),{},D(6),D("6916.8")))
        self.assertEqual(rights.close("2017-08-09",chain,funding),(D(6),{"4806":131},D(0),D(0)))
        self.assertEqual(funding.bank,D(652))
        self.assertEqual(chain.promotions["native::RIGHT::2017-06-30"],"promoted")
        verify_positions({"4806":731.41},{"4806":862.41},[],{"4806":131})

    def test_material_fraction_clock_halts_only_the_exposed_arm(self):
        term = dict(cash="1.6",stock=".02",face="10",pay="2017-08-31",delivery="2017-09-20",
                    fraction_pay=None,fraction_boundary="2017-08-31")
        for quantity, expected in ((204.22296, None), (247.3252, "9")):
            lot = dict(lot_id="native",quantity=quantity,accepted={"code":"2049"})
            chain = SimpleNamespace(wallet={"lots":[lot]},promotions={})
            rights = Rights()
            rights.recognize("2017-08-16","2049",term,chain)
            self.assertIsNone(rights.boundary("2017-08-30",{},{}))
            gap = rights.boundary("2017-08-31",{},{})
            self.assertEqual(gap and gap["cash"],expected)

    def test_published_pair_coverage_and_t2_capacity(self):
        folder = Path(__file__).resolve().parents[1] / "RESULTS/JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110/EVIDENCE"
        raw = gzip.decompress((folder/"paired-ledger.json.gz").read_bytes())
        data = json.loads(raw)
        summary = data["summary"]
        self.assertEqual(summary["coverage"]+summary["excluded"],2194)
        legacy,t2 = data["ledger"]["legacy"],data["ledger"]["t2"]
        self.assertEqual([r["date"] for r in legacy],[r["date"] for r in t2])
        self.assertEqual(len(t2),summary["coverage"])
        self.assertEqual(summary["first_right"]["date"],"2017-06-20")
        self.assertEqual(summary["first_funding_trade"]["date"],"2017-03-15")
        for row in t2:
            f = row["funding"]
            self.assertEqual(D(f["reserved"]),D(f["buy_debit"]))
            self.assertLessEqual(D(f["reserved"]),D(f["confirmed_power"]))
        for book in (legacy,t2):
            for row in book:
                self.assertAlmostEqual(float(D(row["economic_cash"])+D(row["cash_claim"])+D(row["stock_claim"]))+
                                       row["stocks"],row["nav"],places=6)
        receipt=json.loads((folder/"checkpoint-receipt.json").read_bytes())
        self.assertEqual(receipt["ledger_raw_sha256"],sha256(raw).hexdigest())
        self.assertEqual(receipt["checkpoint_sha256"],sha256((folder/"paired-checkpoint.pkl.gz").read_bytes()).hexdigest())
