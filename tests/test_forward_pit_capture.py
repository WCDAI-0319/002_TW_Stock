import json
import tempfile
import unittest
import csv
from pathlib import Path


class ForwardPitCaptureTests(unittest.TestCase):
    def test_persists_append_only_observation_with_required_provenance(self) -> None:
        from CODE.research.forward_pit_capture import persist_observation

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = persist_observation(
                root, "SRC_TEST", b'{"status":"ok"}',
                "2026-09-14T08:00:00+00:00", "https://official.example/api",
                published_at=None, available_at_rule="next session", http_status=200,
            )
            second = persist_observation(
                root, "SRC_TEST", b'{"status":"ok"}',
                "2026-09-14T08:01:00+00:00", "https://official.example/api",
                published_at=None, available_at_rule="next session", http_status=200,
            )
            self.assertNotEqual(first["raw_path"], second["raw_path"])
            metadata = json.loads((root / first["metadata_path"]).read_text(encoding="utf-8"))
            self.assertEqual(metadata["source_id"], "SRC_TEST")
            self.assertEqual(metadata["http_status"], 200)
            self.assertIsNone(metadata["published_at"])
            self.assertEqual(len(metadata["raw_sha256"]), 64)

    def test_unresolved_route_returns_exact_non_attempt_reason(self) -> None:
        from CODE.research.forward_pit_capture import resolve_route

        result = resolve_route("SRC_TWG_P1_7")
        self.assertEqual(result["capture_result"], "NOT_ATTEMPTED_AUTHORITY_ENDPOINT_UNRESOLVED")
        self.assertIn("does not identify", result["exact_blocker"])

    def test_registry_update_keeps_first_capture_pending(self) -> None:
        from CODE.research.forward_pit_capture import apply_bootstrap_results

        with tempfile.TemporaryDirectory() as temp:
            registry = Path(temp) / "registry.csv"
            fields = ["source_id", "product_or_endpoint", "evidence_path", "forward_status", "automation_feasibility", "exact_blocker"]
            with registry.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
                writer.writerow({"source_id": "SRC_TEST", "product_or_endpoint": "generic", "evidence_path": "old", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "automation_feasibility": "PENDING_EVIDENCE", "exact_blocker": "old"})
            apply_bootstrap_results(registry, [{"source_id": "SRC_TEST", "capture_result": "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "identity": "official exact route", "metadata_path": "DATA/raw/forward_pit/SRC_TEST/meta.json", "exact_blocker": ""}])
            with registry.open(encoding="utf-8", newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row["product_or_endpoint"], "official exact route")
            self.assertEqual(row["forward_status"], "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE")
            self.assertIn("additional distinct", row["exact_blocker"])

    def test_schedule_distinguishes_daily_from_mixed_evidence_requirements(self) -> None:
        from CODE.research.forward_pit_capture import schedule_requirement

        self.assertIn("distinct trading/publication sessions", schedule_requirement("DAILY"))
        self.assertIn("Split by documented underlying cadence", schedule_requirement("MIXED"))
