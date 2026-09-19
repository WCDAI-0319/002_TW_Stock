import json
import tempfile
import unittest
from pathlib import Path


from CODE.research.capture_job2_p7_5_margin_forward import capture, capture_same_scope_bundle, source_url, source_urls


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


class Job2P75ForwardCaptureTests(unittest.TestCase):
    def test_source_url_is_date_bound_to_the_official_margin_endpoint(self):
        self.assertEqual(
            "https://www.twse.com.tw/exchangeReport/MI_MARGN?response=json&date=20260918&selectType=ALL",
            source_url("2026-09-18"),
        )

    def test_capture_retains_a_validated_raw_observation_without_trust_promotion(self):
        payload = b'{"stat":"OK","date":"20260918","tables":[{"data":[["x"]]}]}'
        with tempfile.TemporaryDirectory() as temporary:
            target = capture(
                "2026-09-18",
                Path(temporary),
                opener=lambda *_args, **_kwargs: _Response(payload),
            )
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))

            self.assertEqual("SRC_TWG_P7_5", metadata["source_id"])
            self.assertEqual("NOT_PERMITTED_PENDING_SOURCE_CHAIN_CERTIFICATION", metadata["decision_use"])
            self.assertFalse(metadata["trust_state_changed"])
            self.assertEqual(payload, (target / "payload.json").read_bytes())

    def test_same_scope_bundle_retains_margin_issued_shares_and_market_index_context(self):
        payloads = {
            "MI_MARGN": b'{"stat":"OK","tables":[{"data":[["margin"]]}]}',
            "MI_QFIIS": b'{"stat":"OK","data":[["shares"]]}',
            "MI_INDEX": b'{"tables":[{"data":[["close"]]}]}',
        }

        def opener(request, **_kwargs):
            return _Response(next(payload for key, payload in payloads.items() if key in request.full_url))

        with tempfile.TemporaryDirectory() as temporary:
            target = capture_same_scope_bundle("2026-09-18", Path(temporary), opener=opener)
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))

            self.assertEqual(source_urls("2026-09-18"), metadata["source_urls"])
            self.assertEqual("TWSE_MARGIN_ISSUED_SHARES_MARKET_INDEX_CONTEXT_SAME_DATE", metadata["bundle"])
            self.assertEqual(set(payloads), set(metadata["payloads"]))
            self.assertTrue(all((target / filename).is_file() for filename in metadata["payloads"].values()))
            self.assertFalse(metadata["trust_state_changed"])
            self.assertNotIn("market_cap_denominator", metadata)


if __name__ == "__main__":
    unittest.main()
