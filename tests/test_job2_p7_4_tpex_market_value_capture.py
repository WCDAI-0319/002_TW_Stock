import json
import tempfile
import unittest
from pathlib import Path


from CODE.research.capture_job2_p7_4_tpex_market_value import capture, source_url


class _Response:
    status = 200

    def __init__(self, payload: bytes):
        self._payload = payload
        self.headers = {"Content-Type": "text/html; charset=UTF-8", "Last-Modified": "Fri, 18 Sep 2026 07:00:00 GMT"}

    def read(self) -> bytes:
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Job2P74TpexMarketValueCaptureTests(unittest.TestCase):
    def test_source_url_uses_the_dated_official_market_value_result_route(self):
        self.assertEqual(
            "https://www.tpex.org.tw/web/stock/aftertrading/daily_mktval/mkt_result.php?l=en-us&o=htm&d=106/01/12",
            source_url("2017-01-12"),
        )

    def test_capture_retains_a_dated_populated_html_panel_without_trust_promotion(self):
        payload = b"<html><body>Date:2017/01/12<table><tr><td>6488</td></tr></table></body></html>"
        with tempfile.TemporaryDirectory() as temporary:
            target = capture(
                "2017-01-12",
                Path(temporary),
                opener=lambda *_args, **_kwargs: _Response(payload),
            )
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))

            self.assertEqual("SRC_TWG_P7_4", metadata["source_id"])
            self.assertEqual("2017-01-12", metadata["trading_date"])
            self.assertFalse(metadata["trust_state_changed"])
            self.assertEqual("NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION", metadata["decision_use"])
            self.assertNotIn("sector_market_share", metadata)

    def test_two_immediate_captures_get_distinct_append_only_directories(self):
        payload = b"<html><body>Date:2017/01/12<table><tr><td>6488</td></tr></table></body></html>"
        with tempfile.TemporaryDirectory() as temporary:
            first = capture("2017-01-12", Path(temporary), opener=lambda *_args, **_kwargs: _Response(payload))
            second = capture("2017-01-12", Path(temporary), opener=lambda *_args, **_kwargs: _Response(payload))

            self.assertNotEqual(first, second)
            self.assertTrue((first / "payload.html").is_file())
            self.assertTrue((second / "payload.html").is_file())


if __name__ == "__main__":
    unittest.main()
