import json
import tempfile
import unittest
import csv
from pathlib import Path


class ForwardPitCaptureTests(unittest.TestCase):
    def test_isolated_capture_persists_each_result_before_later_failure_and_resumes(self) -> None:
        """A crash after one source cannot erase it or cause a duplicate re-fetch."""
        from CODE.research.forward_pit_capture import run_isolated_first_capture, persist_observation

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            baseline = root / "exact.csv"
            output = root / "isolated.csv"
            fields = ["source_id", "resolution_status", "provider", "exact_route_or_blocker", "required_fields_units", "cadence", "publication_available_at"]
            with baseline.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
                writer.writerow({"source_id": "SRC_A", "resolution_status": "EXACT_FREE_ROUTE_RESOLVED_CAPTURE_PENDING", "provider": "Official A", "exact_route_or_blocker": "https://official.example/a", "required_fields_units": "Date,value", "cadence": "DAILY", "publication_available_at": "next session"})
                writer.writerow({"source_id": "SRC_B", "resolution_status": "EXACT_FREE_ROUTE_RESOLVED_CAPTURE_PENDING", "provider": "Official B", "exact_route_or_blocker": "https://official.example/b", "required_fields_units": "Date,value", "cadence": "WEEKLY", "publication_available_at": "next session"})

            def capture(source_id: str, capture_root: Path, timeout_seconds: int) -> dict[str, str]:
                if source_id == "SRC_B":
                    # The prior transaction must already be durable before this later source fails.
                    with output.open(encoding="utf-8", newline="") as handle:
                        self.assertEqual([row["source_id"] for row in csv.DictReader(handle)], ["SRC_A"])
                    raise OSError("simulated disconnect")
                return {
                    "identity": "Official A",
                    "url": "https://official.example/a",
                    "available_at_rule": "next session",
                    **persist_observation(capture_root, source_id, b'{"a":1}', "2026-09-14T08:00:00+00:00", "https://official.example/a", published_at=None, available_at_rule="next session", http_status=200),
                }

            first = run_isolated_first_capture(baseline, root / "raw", output, expected_count=2, capture_fn=capture)
            self.assertEqual([row["capture_outcome"] for row in first], ["CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "CAPTURE_FAILED_TRANSIENT_NETWORK"])
            with output.open(encoding="utf-8", newline="") as handle:
                self.assertEqual(len(list(csv.DictReader(handle))), 2)

            def must_not_refetch(*_args: object, **_kwargs: object) -> dict[str, str]:
                raise AssertionError("completed source was re-fetched")

            resumed = run_isolated_first_capture(baseline, root / "raw", output, expected_count=2, capture_fn=must_not_refetch)
            self.assertEqual([row["capture_outcome"] for row in resumed], ["CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "CAPTURE_FAILED_TRANSIENT_NETWORK"])

    def test_isolated_result_sync_only_advances_successful_route_records(self) -> None:
        """A failed exact capture keeps its route contract, while a success advances repeat evidence."""
        from CODE.research.forward_pit_capture import apply_isolated_first_capture_results

        with tempfile.TemporaryDirectory() as temp:
            registry = Path(temp) / "registry.csv"
            fields = ["source_id", "product_or_endpoint", "evidence_path", "forward_status", "automation_feasibility", "exact_blocker"]
            with registry.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
                for source_id in ("SRC_SUCCESS", "SRC_FAILURE", "SRC_BLOCKED"):
                    writer.writerow({"source_id": source_id, "product_or_endpoint": source_id + " route", "evidence_path": "old", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "automation_feasibility": "ROUTE_RESOLVED_CAPTURE_PENDING" if source_id != "SRC_BLOCKED" else "BLOCKED_PRECISE_ROUTE_OR_SEMANTICS", "exact_blocker": "unchanged"})
            apply_isolated_first_capture_results(registry, [
                {"source_id": "SRC_SUCCESS", "capture_outcome": "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "metadata_path": "DATA/raw/forward_pit/SRC_SUCCESS/metadata.json", "error_evidence": ""},
                {"source_id": "SRC_FAILURE", "capture_outcome": "CAPTURE_FAILED_ROUTE_RESPONSE", "metadata_path": "", "error_evidence": "HTTP 404"},
            ])
            with registry.open(encoding="utf-8", newline="") as handle:
                rows = {row["source_id"]: row for row in csv.DictReader(handle)}
            self.assertEqual(rows["SRC_SUCCESS"]["automation_feasibility"], "CAPTURED_PENDING_REPEAT")
            self.assertEqual(rows["SRC_SUCCESS"]["evidence_path"], "DATA/raw/forward_pit/SRC_SUCCESS/metadata.json")
            self.assertEqual(rows["SRC_FAILURE"]["automation_feasibility"], "ROUTE_RESOLVED_CAPTURE_PENDING")
            self.assertIn("HTTP 404", rows["SRC_FAILURE"]["exact_blocker"])
            self.assertEqual(rows["SRC_BLOCKED"]["exact_blocker"], "unchanged")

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
