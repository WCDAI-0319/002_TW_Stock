import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "tools" / "validate_dispatch_content.ps1"


class DispatchContentComplianceTests(unittest.TestCase):
    def _run(self, repo: Path) -> tuple[int, dict]:
        result = subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(VALIDATOR),
                "-InputPath", str(repo / "CENTRAL" / "CODEX_INPUT.md"),
                "-AuthorityPath", str(repo / "CENTRAL" / "WORKSPACE_POLICY.md"),
            ],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        return result.returncode, json.loads(result.stdout)

    def test_rejects_verbatim_canonical_authority_repeated_in_dispatch_delta(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / "CENTRAL").mkdir()
            owner = "Use narrow pointer reads before escalating to a broader authority surface."
            (repo / "CENTRAL" / "WORKSPACE_POLICY.md").write_text(owner + "\n", encoding="utf-8")
            (repo / "CENTRAL" / "CODEX_INPUT.md").write_text(
                "status: READY\ntask_id: TEST\ndelta:\n- " + owner + "\n",
                encoding="utf-8",
            )
            code, payload = self._run(repo)
            self.assertNotEqual(0, code)
            self.assertEqual("FAIL", payload["status"])
            self.assertEqual(1, payload["verbatim_authority_lines"])

    def test_allows_authority_pointer_with_task_specific_delta(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / "CENTRAL").mkdir()
            (repo / "CENTRAL" / "WORKSPACE_POLICY.md").write_text(
                "Use narrow pointer reads before escalating to a broader authority surface.\n",
                encoding="utf-8",
            )
            (repo / "CENTRAL" / "CODEX_INPUT.md").write_text(
                "status: READY\ntask_id: TEST\nauthority: CENTRAL/WORKSPACE_POLICY.md#Read-Minimization\n"
                "delta:\n- Add a focused check for this task's exact lifecycle transition.\n",
                encoding="utf-8",
            )
            code, payload = self._run(repo)
            self.assertEqual(0, code, payload)
            self.assertEqual("PASS", payload["status"])


if __name__ == "__main__":
    unittest.main()
