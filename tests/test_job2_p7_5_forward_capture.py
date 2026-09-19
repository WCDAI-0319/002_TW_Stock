import json
import tempfile
import unittest
from pathlib import Path


from CODE.research.capture_job2_p7_5_margin_forward import capture, source_url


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


if __name__ == "__main__":
    unittest.main()
