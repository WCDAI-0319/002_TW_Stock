import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from CODE.monster50.corporate_action_source import (
    apply_post_event_quarantine,
    materialize_twse_ex_right_events_from_bytes,
    twse_ex_right_events_url,
)


class Monster50CorporateActionSourceTests(unittest.TestCase):
    def test_builds_range_bound_official_ex_right_url(self):
        self.assertEqual(
            "https://www.twse.com.tw/rwd/en/exRight/TWT49U?response=json&startDate=20170101&endDate=20171231",
            twse_ex_right_events_url("2017-01-01", "2017-12-31"),
        )

    def test_preserves_raw_bytes_and_normalizes_reference_price_events(self):
        payload_bytes = json.dumps(
            {
                "stat": "OK",
                "fields": [
                    "Date",
                    "Security Code",
                    "Closing Price before Ex-right/Ex-dividend",
                    "Ex-right/Ex-dividend Reference Price",
                    "Limit Up",
                    "Limit Down",
                    "Opening Reference Price",
                    "Ex-dividend Reference Price",
                ],
                "data": [["2017/01/10", "2330", "180.00", "170.00", "187.00", "153.00", "170.00", "170.00"]],
            },
            ensure_ascii=False,
        ).encode("utf-8")

        with TemporaryDirectory() as temporary_directory:
            output_dir = Path(temporary_directory)
            report = materialize_twse_ex_right_events_from_bytes(
                period_start="2017-01-01",
                period_end="2017-12-31",
                payload_bytes=payload_bytes,
                output_dir=output_dir,
                retrieved_at="2026-09-09T14:00:00+08:00",
            )

            self.assertEqual("PIT_PROXY_RESEARCH_ONLY", report["pit_status"])
            self.assertEqual(1, report["row_count"])
            self.assertEqual(payload_bytes, (output_dir / "TWSE_2017-2017_TWT49U.json").read_bytes())
            self.assertIn("2017-01-10,2330,180.00,170.00", (output_dir / "TWSE_2017-2017_ex_right_events.csv").read_text())
            manifest = json.loads((output_dir / "TWSE_2017-2017_source_manifest.json").read_text())
            self.assertEqual(hashlib.sha256(payload_bytes).hexdigest(), manifest["source_sha256"])
            self.assertEqual("raw_http_response_bytes", manifest["hash_basis"])
            self.assertEqual("event_date_close_then_next_session", manifest["available_at_rule"])

    def test_fails_closed_when_payload_is_not_a_successful_reference_price_table(self):
        with TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(ValueError, "reference-price"):
                materialize_twse_ex_right_events_from_bytes(
                    period_start="2017-01-01",
                    period_end="2017-12-31",
                    payload_bytes=b'{"stat":"Data Not Found!"}',
                    output_dir=Path(temporary_directory),
                    retrieved_at="2026-09-09T14:00:00+08:00",
                )

    def test_quarantines_event_day_and_following_trading_sessions_per_code(self):
        market = pd.DataFrame(
            {
                "date": ["2017-01-02", "2017-01-03", "2017-01-04", "2017-01-02", "2017-01-03", "2017-01-04"],
                "code": ["2330", "2330", "2330", "2317", "2317", "2317"],
            }
        )
        events = pd.DataFrame({"event_date": ["2017-01-03"], "code": ["2330"]})

        result = apply_post_event_quarantine(market, events, sessions=1)

        self.assertEqual([False, True, True], result.loc[result["code"].eq("2330"), "ca_quarantine60"].tolist())
        self.assertEqual([True, False, False], result.loc[result["code"].eq("2330"), "ca_quarantine_clean"].tolist())
        self.assertTrue(result.loc[result["code"].eq("2317"), "ca_quarantine_clean"].all())

    def test_rejects_nonpositive_quarantine_length(self):
        market = pd.DataFrame({"date": ["2017-01-02"], "code": ["2330"]})
        events = pd.DataFrame({"event_date": ["2017-01-02"], "code": ["2330"]})
        with self.assertRaisesRegex(ValueError, "positive"):
            apply_post_event_quarantine(market, events, sessions=0)


if __name__ == "__main__":
    unittest.main()
