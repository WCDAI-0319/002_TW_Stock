import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from CODE.monster50.market_source import (
    materialize_twse_market_day_from_bytes,
    twse_market_day_url,
)


class Monster50MarketSourceTests(unittest.TestCase):
    def test_builds_dated_all_market_url(self):
        self.assertEqual(
            "https://www.twse.com.tw/exchangeReport/MI_INDEX?response=json&date=20170103&type=ALLBUT0999",
            twse_market_day_url("2017-01-03"),
        )

    def test_materializes_raw_bytes_normalized_rows_and_amber_manifest(self):
        payload_bytes = json.dumps(
            {
                "tables": [
                    {
                        "fields": [
                            "證券代號", "證券名稱", "成交股數", "成交筆數", "成交金額", "開盤價", "最高價", "最低價", "收盤價"
                        ],
                        "data": [["2330", "TSMC", "1,000", "10", "500", "100", "110", "99", "108"]],
                    }
                ]
            },
            ensure_ascii=False,
        ).encode("utf-8")

        with TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            report = materialize_twse_market_day_from_bytes(
                trade_date="2017-01-03",
                payload_bytes=payload_bytes,
                output_dir=output_dir,
                retrieved_at="2026-09-09T12:00:00+08:00",
            )

            self.assertEqual("PIT_AMBER", report["pit_status"])
            self.assertEqual(1, report["row_count"])
            self.assertEqual(payload_bytes, (output_dir / "TWSE_2017-01-03_ALLBUT0999.json").read_bytes())
            self.assertIn("2330", (output_dir / "TWSE_2017-01-03_market.csv").read_text())
            manifest = json.loads((output_dir / "TWSE_2017-01-03_source_manifest.json").read_text())
            self.assertEqual(hashlib.sha256(payload_bytes).hexdigest(), manifest["source_sha256"])
            self.assertEqual("raw_http_response_bytes", manifest["hash_basis"])
            self.assertEqual("official_raw_prices_corporate_action_unreconciled", manifest["price_convention"])

    def test_fails_closed_when_no_ohlcv_table_exists(self):
        with TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(ValueError, "OHLCV"):
                materialize_twse_market_day_from_bytes(
                    trade_date="2017-01-03",
                    payload_bytes=b'{"tables": [{"fields": ["index"], "data": [["x"]]}]}',
                    output_dir=Path(temporary_directory),
                    retrieved_at="2026-09-09T12:00:00+08:00",
                )


if __name__ == "__main__":
    unittest.main()
