import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.remote_governance_verification import resolve_auth_token


ROOT = Path(__file__).resolve().parents[1]
TERMINAL_EVIDENCE = ROOT / "tools" / "validate_terminal_evidence.ps1"
TASK_ID = "GOV74R-TERMINAL-WORKFLOW-RELIABILITY-FIX-20260919"


class TerminalWorkflowReliabilityTests(unittest.TestCase):
    def _validate(self, repo: Path, evidence: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(TERMINAL_EVIDENCE),
                "-RepoPath", str(repo), "-Evidence", str(evidence), "-TaskId", TASK_ID, "-Status", "COMPLETE",
            ],
            capture_output=True,
            text=True,
        )

    def test_credential_helper_supplies_auth_when_environment_is_empty(self):
        helper_input = []

        def helper(request: str) -> str:
            helper_input.append(request)
            return "protocol=https\nhost=github.com\nusername=fixture\npassword=fixture-only-token\n\n"

        token = resolve_auth_token({}, credential_runner=helper)

        self.assertEqual("fixture-only-token", token)
        self.assertEqual("protocol=https\nhost=github.com\n\n", helper_input[0])

    def test_environment_token_has_priority_over_credential_helper(self):
        def helper(_: str) -> str:
            raise AssertionError("credential helper must not run when environment authentication exists")

        self.assertEqual("environment-fixture", resolve_auth_token({"GH_TOKEN": "environment-fixture"}, credential_runner=helper))

    def test_credential_resolution_failure_never_echoes_helper_output(self):
        with self.assertRaisesRegex(PermissionError, "REMOTE_AUTH_UNAVAILABLE") as context:
            resolve_auth_token({}, credential_runner=lambda _: "username=fixture\nnote=fixture-only-token\n")

        self.assertNotIn("fixture-only-token", str(context.exception))

    def test_terminal_evidence_rejects_abbreviated_task_id_before_push(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            evidence = repo / "evidence.md"
            evidence.write_text("Task: GOV74R\nStatus: COMPLETE\n", encoding="utf-8")

            result = self._validate(repo, evidence)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("NOT_TERMINAL:evidence_invalid", result.stderr + result.stdout)

    def test_terminal_evidence_accepts_exact_task_id_and_status_before_push(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            evidence = repo / "evidence.md"
            evidence.write_text(f"Task: {TASK_ID}\nStatus: COMPLETE\n", encoding="utf-8")

            result = self._validate(repo, evidence)

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("PASS", result.stdout)

    def test_terminal_status_token_passes_when_status_validator_passes(self):
        current_task_id = "JOB2A3-TWG-TRUST-POLICY-RELAXATION-RECONCILIATION-20260919"
        result = subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(TERMINAL_EVIDENCE),
                "-RepoPath", str(ROOT), "-Evidence", str(ROOT / "RESULTS" / "JOB2A3_TWG_TRUST_POLICY_RELAXATION_RECONCILIATION_20260919.md"),
                "-TaskId", current_task_id, "-Status", "COMPLETE", "-TerminalStatusSyncToken", "JOB2A3",
            ],
            capture_output=True,
            text=True,
        )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
