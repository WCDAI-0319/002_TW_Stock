import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from CODE.monster50.pit_sources import (
    build_category_seed_snapshot,
    materialize_seed_snapshot,
    twse_category_url,
)


class Monster50PitSourceTests(unittest.TestCase):
    def test_reconciled_snapshot_remains_amber_until_event_chain_is_certified(self):
        report = build_category_seed_snapshot(
            exchange="TWSE",
            trade_date="2017-01-03",
            all_payload={"data": [["2330", "TSMC"], ["2357", "ASUS"]]},
            category_payloads={
                "24": {"industry_name": "Semiconductor", "data": [["2330", "TSMC"]]},
                "25": {"industry_name": "Computer", "data": [["2357", "ASUS"]]},
            },
        )

        self.assertEqual("PASS_RECONCILED", report["status"])
        self.assertEqual("PIT_AMBER", report["pit_status"])
        self.assertEqual([], report["missing_from_categories"])
        self.assertEqual([], report["duplicate_memberships"])
        self.assertEqual("24", report["rows"][0]["industry_code"])

    def test_snapshot_fails_closed_when_membership_is_missing_or_duplicated(self):
        report = build_category_seed_snapshot(
            exchange="TWSE",
            trade_date="2017-01-03",
            all_payload={"data": [["2330", "TSMC"], ["2303", "UMC"], ["2357", "ASUS"]]},
            category_payloads={
                "24": {"industry_name": "Semiconductor", "data": [["2330", "TSMC"], ["2303", "UMC"]]},
                "25": {"industry_name": "Computer", "data": [["2303", "UMC"]]},
            },
        )

        self.assertEqual("FAIL_RECONCILIATION", report["status"])
        self.assertEqual(["2357"], report["missing_from_categories"])
        self.assertEqual(["2303"], report["duplicate_memberships"])

    def test_twse_seed_url_keeps_the_requested_as_of_date_and_category(self):
        self.assertEqual(
            "https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d?date=20170103&selectType=24&response=json",
            twse_category_url("2017-01-03", "24"),
        )

    def test_materialization_preserves_payloads_rows_and_reconciliation_report(self):
        payloads = {
            twse_category_url("2017-01-03", "ALL"): {"data": [["2330", "TSMC"]]},
            twse_category_url("2017-01-03", "24"): {"data": [["2330", "TSMC"]]},
        }

        with TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            report = materialize_seed_snapshot(
                exchange="TWSE",
                trade_date="2017-01-03",
                industry_types={"24": "Semiconductor"},
                output_dir=output_dir,
                fetch_json=payloads.__getitem__,
            )

            self.assertEqual("PASS_RECONCILED", report["status"])
            self.assertTrue((output_dir / "TWSE_2017-01-03_ALL.json").exists())
            self.assertTrue((output_dir / "TWSE_2017-01-03_24.json").exists())
            self.assertIn("2330", (output_dir / "TWSE_2017-01-03_industry_membership_seed.csv").read_text())
            saved_report = json.loads(
                (output_dir / "TWSE_2017-01-03_reconciliation_report.json").read_text()
            )
            self.assertEqual("PIT_AMBER", saved_report["pit_status"])


if __name__ == "__main__":
    unittest.main()
