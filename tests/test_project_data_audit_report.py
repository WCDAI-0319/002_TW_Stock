import json
import tempfile
import unittest
from pathlib import Path


class ProjectDataAuditReportTests(unittest.TestCase):
    def test_report_is_pending_when_all_current_dependencies_lack_capture_evidence(self) -> None:
        from CODE.research.project_data_audit_report import build_report, render_markdown

        rows = [
            {"dependency_id": "A", "module": "Monster50", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "historical_status": "HISTORICAL_FAIL", "operational_state": "BLOCKED"},
            {"dependency_id": "B", "module": "TW_G", "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "historical_status": "HISTORICAL_FAIL", "operational_state": "BLOCKED"},
        ]
        report = build_report(rows)
        self.assertEqual(report["recommendation"], "PROJECT_WIDE_DATA_TRUST_GATE_PENDING_EVIDENCE")
        self.assertEqual(report["counts"]["total_dependencies"], 2)
        self.assertEqual(report["counts"]["forward_pit_certifiable"], 0)
        self.assertEqual(report["audit_checks"]["repository_ownership"], "PASS")
        self.assertIn(report["audit_id"], render_markdown(report))
