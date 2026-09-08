import json
import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from CODE.monster50.pit_sources import (
    build_category_seed_snapshot,
    materialize_seed_snapshot,
    materialize_seed_snapshot_from_bytes,
    tpex_category_url,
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
                retrieved_at="2026-09-09T02:25:00+08:00",
            )

            self.assertEqual("PASS_RECONCILED", report["status"])
            self.assertTrue((output_dir / "TWSE_2017-01-03_ALL.json").exists())
            self.assertTrue((output_dir / "TWSE_2017-01-03_24.json").exists())
            self.assertIn("2330", (output_dir / "TWSE_2017-01-03_industry_membership_seed.csv").read_text())
            saved_report = json.loads(
                (output_dir / "TWSE_2017-01-03_reconciliation_report.json").read_text()
            )
            self.assertEqual("PIT_AMBER", saved_report["pit_status"])

    def test_tpex_seed_url_uses_roc_date_and_category(self):
        self.assertEqual(
            "https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate?date=106/01/03&cate=24",
            tpex_category_url("2017-01-03", "24"),
        )

    def test_tpex_materialization_records_payload_provenance(self):
        all_url = "https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate?date=106/01/03&cate="
        category_url = "https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate?date=106/01/03&cate=24"
        payloads = {
            all_url: {"tables": [{"data": [["6488", "GlobalWafers"]]}]},
            category_url: {"tables": [{"data": [["6488", "GlobalWafers"]]}]},
        }

        with TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            report = materialize_seed_snapshot(
                exchange="TPEX",
                trade_date="2017-01-03",
                industry_types={"24": "Semiconductor"},
                output_dir=output_dir,
                fetch_json=payloads.__getitem__,
                retrieved_at="2026-09-09T02:30:00+08:00",
            )

            manifest = json.loads((output_dir / "TPEX_2017-01-03_source_manifest.json").read_text())
            membership_rows = (output_dir / "TPEX_2017-01-03_industry_membership_seed.csv").read_text()
            self.assertEqual(1, report["membership_row_count"])
            self.assertIn("6488", membership_rows)
            self.assertEqual("2026-09-09T02:30:00+08:00", manifest["retrieved_at"])
            self.assertEqual([all_url, category_url], [item["source_url"] for item in manifest["payloads"]])
            self.assertTrue(all(len(item["sha256"]) == 64 for item in manifest["payloads"]))

    def test_byte_materialization_preserves_raw_response_and_hashes_it_as_raw(self):
        all_url = "https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d?date=20170103&selectType=ALL&response=json"
        category_url = "https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d?date=20170103&selectType=24&response=json"
        all_bytes = b'{"data":[["2330","TSMC"]]}'
        category_bytes = b'{"data":[["2330","TSMC"]]}'
        payload_bytes = {all_url: all_bytes, category_url: category_bytes}

        with TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            materialize_seed_snapshot_from_bytes(
                exchange="TWSE",
                trade_date="2017-01-03",
                industry_types={"24": "Semiconductor"},
                output_dir=output_dir,
                fetch_bytes=payload_bytes.__getitem__,
                retrieved_at="2026-09-09T02:40:00+08:00",
            )

            self.assertEqual(all_bytes, (output_dir / "TWSE_2017-01-03_ALL.json").read_bytes())
            manifest = json.loads((output_dir / "TWSE_2017-01-03_source_manifest.json").read_text())
            self.assertEqual(hashlib.sha256(all_bytes).hexdigest(), manifest["payloads"][0]["sha256"])
            self.assertEqual("raw_http_response_bytes", manifest["payloads"][0]["hash_basis"])


if __name__ == "__main__":
    unittest.main()
