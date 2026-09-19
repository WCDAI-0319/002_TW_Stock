import json
import tempfile
import unittest
from pathlib import Path


from CODE.research.capture_job2_p7_1_valuation import capture_same_date_bundle, source_urls


class _Response:
    status = 200

    def __init__(self, payload: bytes):
        self._payload = payload
        self.headers = {"Content-Type": "application/json", "Last-Modified": "Fri, 18 Sep 2026 07:00:00 GMT"}

    def read(self) -> bytes:
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Job2P71ValuationCaptureTests(unittest.TestCase):
    def test_source_urls_use_dated_official_all_market_endpoints(self):
        self.assertEqual(
            {
                "TWSE_BWIBBU": "https://www.twse.com.tw/rwd/zh/afterTrading/BWIBBU_d?date=20170112&selectType=ALL&response=json",
                "TPEX_PE": "https://www.tpex.org.tw/www/zh-tw/afterTrading/peQryDate?date=106/01/12&cate=",
            },
            source_urls("2017-01-12"),
        )

    def test_capture_retains_two_populated_raw_panels_without_calculation_or_trust_promotion(self):
        payloads = {
            "TWSE_BWIBBU": b'{"stat":"OK","data":[["2330"]]}',
            "TPEX_PE": b'{"stat":"ok","tables":[{"data":[["6488"]]}]}',
        }

        def opener(request, **_kwargs):
            source_key = "TWSE_BWIBBU" if "twse.com.tw" in request.full_url else "TPEX_PE"
            return _Response(payloads[source_key])

        with tempfile.TemporaryDirectory() as temporary:
            target = capture_same_date_bundle("2017-01-12", Path(temporary), opener=opener)
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))

            self.assertEqual(source_urls("2017-01-12"), metadata["source_urls"])
            self.assertEqual("NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION", metadata["decision_use"])
            self.assertFalse(metadata["trust_state_changed"])
            self.assertNotIn("calculated_value", metadata)
            self.assertTrue(all((target / filename).is_file() for filename in metadata["payloads"].values()))


if __name__ == "__main__":
    unittest.main()
