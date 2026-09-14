import tempfile
import unittest
from pathlib import Path


class PitEvidenceTests(unittest.TestCase):
    def test_single_capture_is_pending_and_repeated_immutable_captures_certify(self) -> None:
        from CODE.research.pit_evidence import assess_capture_series

        self.assertEqual(
            assess_capture_series([{"capture_id": "one", "captured_at": "2026-09-14T00:00:00Z", "raw_sha256": "a" * 64}]),
            "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
        )
        self.assertEqual(
            assess_capture_series(
                [
                    {"capture_id": "one", "captured_at": "2026-09-12T00:00:00Z", "raw_sha256": "a" * 64},
                    {"capture_id": "two", "captured_at": "2026-09-13T00:00:00Z", "raw_sha256": "b" * 64},
                ]
            ),
            "FORWARD_PIT_CERTIFIABLE",
        )

    def test_capture_writes_immutable_raw_and_metadata(self) -> None:
        from CODE.research.pit_evidence import record_capture

        with tempfile.TemporaryDirectory() as temp:
            result = record_capture(
                Path(temp), "SRC_TEST", b"date,value\n2026-09-14,1\n", "2026-09-14T00:00:00Z", "https://example.invalid/data"
            )
            self.assertTrue((Path(temp) / result["raw_path"]).exists())
            self.assertTrue((Path(temp) / result["metadata_path"]).exists())
            self.assertEqual(len(result["raw_sha256"]), 64)
