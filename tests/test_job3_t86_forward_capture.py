import json
import tempfile
import unittest
from pathlib import Path


class _Response:
    status = 200

    def __init__(self, payload: bytes):
        self._payload = payload
        self.headers = {
            "Content-Type": "application/json; charset=utf-8",
            "Date": "Fri, 25 Sep 2026 02:46:00 GMT",
            "ETag": '"t86-observation"',
        }

    def read(self) -> bytes:
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


class Job3T86ForwardCaptureTests(unittest.TestCase):
    def test_source_url_uses_one_official_dated_t86_endpoint(self):
        from CODE.research.capture_job3_t86_forward import source_url

        self.assertEqual(
            "https://www.twse.com.tw/rwd/en/fund/T86?date=20260925&selectType=ALL&response=json",
            source_url("2026-09-25"),
        )

    def test_capture_retains_raw_and_schema_but_no_strategy_values(self):
        from CODE.research.capture_job3_t86_forward import capture

        payload = json.dumps({
            "stat": "OK",
            "date": "20260925",
            "fields": ["Security Code", "Foreign Difference"],
            "data": [["2330", "1,234"], ["0050", "-56"]],
        }).encode("utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            target = capture(
                "2026-09-25",
                Path(temporary),
                opener=lambda *_args, **_kwargs: _Response(payload),
            )
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))
            schema = json.loads((target / "schema.json").read_text(encoding="utf-8"))

            self.assertEqual("SRC_TWG_P3_8", metadata["source_id"])
            self.assertEqual("SOURCE_OBSERVATION_ONLY_NO_STRATEGY_OUTCOMES", metadata["decision_use"])
            self.assertEqual("UNKNOWN_FAIL_CLOSED", metadata["publication_timing_status"])
            self.assertEqual(payload, (target / "payload.json").read_bytes())
            self.assertEqual(["Security Code", "Foreign Difference"], schema["fields"])
            self.assertEqual(2, schema["row_count"])
            self.assertNotIn("data", schema)
            self.assertNotIn("2330", (target / "schema.json").read_text(encoding="utf-8"))

    def test_capture_rejects_non_populated_or_ragged_t86_response(self):
        from CODE.research.capture_job3_t86_forward import validate_document

        with self.assertRaisesRegex(ValueError, "populated"):
            validate_document({"stat": "OK", "fields": ["Security Code"], "data": []})
        with self.assertRaisesRegex(ValueError, "row width"):
            validate_document({"stat": "OK", "fields": ["Security Code", "Net"], "data": [["2330"]]})

    def test_capture_retains_nonpublished_source_response_for_fail_closed_timing_evidence(self):
        from CODE.research.capture_job3_t86_forward import capture

        payload = b'{"stat":"The data is not available yet","data":[]}'
        with tempfile.TemporaryDirectory() as temporary:
            target = capture(
                "2026-09-25",
                Path(temporary),
                opener=lambda *_args, **_kwargs: _Response(payload),
            )
            metadata = json.loads((target / "metadata.json").read_text(encoding="utf-8"))

            self.assertEqual("NON_POPULATED_FAIL_CLOSED", metadata["capture_state"])
            self.assertEqual(payload, (target / "payload.json").read_bytes())
            self.assertFalse((target / "schema.json").exists())

    def test_capture_preserves_group_semantics_without_copying_value_rows(self):
        from CODE.research.capture_job3_t86_forward import capture

        payload = json.dumps({
            "stat": "OK",
            "date": "20260924",
            "title": "Daily Trading Details",
            "fields": ["Security Code", "Difference"],
            "groups": [{"start": 0, "span": 1, "title": ""}, {"start": 1, "span": 1, "title": "Foreign Investors"}],
            "notes": ["Original transactions only"],
            "data": [["2330", "1,234"]],
        }).encode("utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            target = capture(
                "2026-09-24",
                Path(temporary),
                opener=lambda *_args, **_kwargs: _Response(payload),
            )
            schema = json.loads((target / "schema.json").read_text(encoding="utf-8"))

            self.assertEqual("Daily Trading Details", schema["title"])
            self.assertEqual("Foreign Investors", schema["groups"][1]["title"])
            self.assertEqual(["Original transactions only"], schema["notes"])
            self.assertNotIn("2330", json.dumps(schema))

    def test_replay_schema_rebuilds_the_value_free_capture_sidecar(self):
        from CODE.research.capture_job3_t86_forward import replay_schema

        payload = json.dumps({
            "stat": "OK", "date": "20260924", "title": "Daily Trading Details",
            "fields": ["Security Code", "Difference"],
            "groups": [{"start": 0, "span": 1, "title": ""}, {"start": 1, "span": 1, "title": "Foreign Investors"}],
            "notes": ["Original transactions only"], "data": [["2330", "1,234"]],
        }).encode("utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            raw = Path(temporary) / "payload.json"
            raw.write_bytes(payload)
            schema = replay_schema(raw, "2026-09-24")

            self.assertEqual("20260924", schema["document_date"])
            self.assertEqual(1, schema["row_count"])
            self.assertEqual("Foreign Investors", schema["groups"][1]["title"])
            self.assertNotIn("2330", json.dumps(schema))


if __name__ == "__main__":
    unittest.main()
