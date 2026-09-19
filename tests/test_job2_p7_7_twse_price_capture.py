import json
import tempfile
import unittest
from pathlib import Path


from CODE.research.capture_job2_p7_7_twse_price import capture, source_url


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


class Job2P77TwsePriceCaptureTests(unittest.TestCase):
    def test_source_url_is_dated_to_one_official_security_month(self):
        self.assertEqual(
            "https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&date=20170101&stockNo=2330",
            source_url("2017-01-12", "2330"),
        )

    def test_capture_retains_one_populated_raw_month_without_trust_promotion(self):
        payload = b'{"stat":"OK","data":[["106/01/12","100"]]}'
        with tempfile.TemporaryDirectory() as temporary:
            target = capture(
                "2017-01-12",
                "2330",
                Path(temporary),
                opener=lambda *_args, **_kwargs: _Response(payload),
            )
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))

            self.assertEqual("SRC_TWG_P7_7", metadata["source_id"])
            self.assertFalse(metadata["trust_state_changed"])
            self.assertEqual("NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION", metadata["decision_use"])
            self.assertNotIn("listing_date", metadata)
            self.assertEqual(payload, (target / "payload.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
