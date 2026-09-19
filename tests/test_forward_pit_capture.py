import json
import tempfile
import unittest
import csv
from pathlib import Path


class ForwardPitCaptureTests(unittest.TestCase):
    def test_prospective_accumulation_retries_failures_and_does_not_refetch_same_cycle(self) -> None:
        """A retry gets a durable row, while a retained same-session observation is due-gated."""
        from CODE.research.forward_pit_capture import run_prospective_evidence_accumulation, persist_observation

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            initial = root / "job71.csv"
            output = root / "job72.csv"
            prior = persist_observation(root / "raw", "SRC_REPEAT", b"prior", "2026-09-14T08:00:00+00:00", "https://official.example/repeat", published_at="Sun, 13 Sep 2026 01:50:55 GMT", available_at_rule="next session", http_status=200)
            fields = ["source_id", "provider", "route", "frequency", "capture_outcome", "error_evidence", "partial_artifact", "raw_path", "metadata_path", "raw_sha256", "retrieved_at", "published_at", "available_at_rule", "http_status", "next_safe_retry_requirement"]
            with initial.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader()
                writer.writerow({"source_id": "SRC_RETRY", "provider": "Official retry", "route": "https://official.example/retry", "frequency": "DAILY", "capture_outcome": "CAPTURE_FAILED_TRANSIENT_NETWORK", "error_evidence": "timeout", "partial_artifact": "NONE", "raw_path": "", "metadata_path": "", "raw_sha256": "", "retrieved_at": "2026-09-14T08:00:00+00:00", "published_at": "", "available_at_rule": "next session", "http_status": "", "next_safe_retry_requirement": "later session"})
                writer.writerow({"source_id": "SRC_REPEAT", "provider": "Official repeat", "route": "https://official.example/repeat", "frequency": "DAILY", "capture_outcome": "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "error_evidence": "", "partial_artifact": "RETAINED_VERIFIED", **{key: prior[key] for key in ("raw_path", "metadata_path", "raw_sha256", "retrieved_at", "published_at", "http_status")}, "available_at_rule": "next session", "next_safe_retry_requirement": "later session"})

            calls = []
            def capture(source_id: str, capture_root: Path, timeout_seconds: int) -> dict[str, str]:
                calls.append(source_id)
                return {"identity": "Official retry", "url": "https://official.example/retry", "available_at_rule": "next session", **persist_observation(capture_root, source_id, b"retry", "2026-09-14T08:10:00+00:00", "https://official.example/retry", published_at=None, available_at_rule="next session", http_status=200)}

            rows = run_prospective_evidence_accumulation(initial, root / "raw", output, expected_retry_count=1, expected_repeat_count=1, capture_fn=capture)
            self.assertEqual(calls, ["SRC_RETRY"])
            self.assertEqual([row["job72_outcome"] for row in rows], ["RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "NOT_DUE_FOR_DISTINCT_REPEAT"])
            with output.open(encoding="utf-8", newline="") as handle:
                self.assertEqual(len(list(csv.DictReader(handle))), 2)

            rerun = run_prospective_evidence_accumulation(initial, root / "raw", output, expected_retry_count=1, expected_repeat_count=1, capture_fn=lambda *_: (_ for _ in ()).throw(AssertionError("completed source re-fetched")))
            self.assertEqual([row["job72_outcome"] for row in rerun], ["RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "NOT_DUE_FOR_DISTINCT_REPEAT"])

    def test_prospective_result_sync_preserves_not_due_route_and_updates_schedule(self) -> None:
        """A due gate changes only repeat eligibility, while a retry success retains its evidence path."""
        from CODE.research.forward_pit_capture import apply_prospective_evidence_results

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            registry = root / "registry.csv"
            schedule = root / "schedule.csv"
            registry_fields = ["source_id", "evidence_path", "forward_status", "automation_feasibility", "exact_blocker"]
            with registry.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=registry_fields); writer.writeheader()
                writer.writerow({"source_id": "SRC_RETRY", "evidence_path": "old", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "automation_feasibility": "ROUTE_RESOLVED_CAPTURE_PENDING", "exact_blocker": "exact route"})
                writer.writerow({"source_id": "SRC_REPEAT", "evidence_path": "first-meta", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "automation_feasibility": "CAPTURED_PENDING_REPEAT", "exact_blocker": "first capture pending"})
            schedule_fields = ["source_id", "frequency", "first_capture_status", "evidence_required", "next_command", "exact_blocker"]
            with schedule.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=schedule_fields); writer.writeheader()
                writer.writerow({"source_id": "SRC_RETRY", "frequency": "DAILY", "first_capture_status": "old", "evidence_required": "old", "next_command": "capture", "exact_blocker": "exact route"})
                writer.writerow({"source_id": "SRC_REPEAT", "frequency": "MONTHLY", "first_capture_status": "old", "evidence_required": "old", "next_command": "capture", "exact_blocker": "first capture pending"})
            apply_prospective_evidence_results(registry, schedule, [
                {"source_id": "SRC_RETRY", "baseline": "A_TRANSIENT_RETRY", "job72_outcome": "RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "metadata_path": "new-meta", "next_evidence_requirement": "daily repeat"},
                {"source_id": "SRC_REPEAT", "baseline": "B_REPEAT_DUE_GATE", "job72_outcome": "NOT_DUE_FOR_DISTINCT_REPEAT", "metadata_path": "", "next_evidence_requirement": "next monthly cycle"},
            ])
            with registry.open(encoding="utf-8", newline="") as handle:
                rows = {row["source_id"]: row for row in csv.DictReader(handle)}
            with schedule.open(encoding="utf-8", newline="") as handle:
                schedule_rows = {row["source_id"]: row for row in csv.DictReader(handle)}
            self.assertEqual(rows["SRC_RETRY"]["evidence_path"], "new-meta")
            self.assertEqual(rows["SRC_REPEAT"]["evidence_path"], "first-meta")
            self.assertEqual(rows["SRC_REPEAT"]["exact_blocker"], "first capture pending")
            self.assertEqual(schedule_rows["SRC_REPEAT"]["first_capture_status"], "NOT_DUE_FOR_DISTINCT_REPEAT")
            self.assertEqual(schedule_rows["SRC_REPEAT"]["evidence_required"], "next monthly cycle")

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
                    writer.writerow({"source_id": source_id, "product_or_endpoint": source_id + " route", "evidence_path": "old", "forward_status": "FORWARD_PIT_CERTIFIABLE" if source_id == "SRC_SUCCESS" else "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "automation_feasibility": "CERTIFIED_DETERMINISTIC_RECONSTRUCTION" if source_id == "SRC_SUCCESS" else ("ROUTE_RESOLVED_CAPTURE_PENDING" if source_id != "SRC_BLOCKED" else "BLOCKED_PRECISE_ROUTE_OR_SEMANTICS"), "exact_blocker": "unchanged"})
            apply_isolated_first_capture_results(registry, [
                {"source_id": "SRC_SUCCESS", "capture_outcome": "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT", "metadata_path": "DATA/raw/forward_pit/SRC_SUCCESS/metadata.json", "error_evidence": ""},
                {"source_id": "SRC_FAILURE", "capture_outcome": "CAPTURE_FAILED_ROUTE_RESPONSE", "metadata_path": "", "error_evidence": "HTTP 404"},
            ])
            with registry.open(encoding="utf-8", newline="") as handle:
                rows = {row["source_id"]: row for row in csv.DictReader(handle)}
            self.assertEqual(rows["SRC_SUCCESS"]["automation_feasibility"], "CERTIFIED_DETERMINISTIC_RECONSTRUCTION")
            self.assertEqual(rows["SRC_SUCCESS"]["forward_status"], "FORWARD_PIT_CERTIFIABLE")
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
