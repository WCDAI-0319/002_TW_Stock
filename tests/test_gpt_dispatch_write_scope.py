import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "tools" / "gpt_dispatch_write_scope.ps1"


class GptDispatchWriteScopeTests(unittest.TestCase):
    def _git(self, repo: Path, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()

    def _commit(self, repo: Path, message: str) -> str:
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", message)
        return self._git(repo, "rev-parse", "HEAD")

    def _guard(self, repo: Path, base: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(GUARD), "-BaseCommit", base],
            cwd=repo,
            capture_output=True,
            text=True,
        )

    def _repo_at_base(self) -> tuple[tempfile.TemporaryDirectory[str], Path, str]:
        temporary = tempfile.TemporaryDirectory()
        repo = Path(temporary.name)
        self._git(repo, "init")
        self._git(repo, "config", "user.email", "test@example.invalid")
        self._git(repo, "config", "user.name", "Scope Test")
        (repo / "CENTRAL").mkdir()
        (repo / "DATA" / "Download").mkdir(parents=True)
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text("status: COMPLETE\n", encoding="utf-8")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text("status: COMPLETE\n", encoding="utf-8")
        return temporary, repo, self._commit(repo, "base")

    def test_allows_only_control_pair_and_download_after_dispatch_base(self):
        temporary, repo, base = self._repo_at_base()
        with temporary:
            (repo / "CENTRAL" / "CODEX_INPUT.md").write_text("status: READY\n", encoding="utf-8")
            (repo / "DATA" / "Download" / "HANDOFF.md").write_text("payload\n", encoding="utf-8")
            self._commit(repo, "dispatch")
            result = self._guard(repo, base)
            self.assertEqual(0, result.returncode, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual("PASS", payload["status"])
            self.assertEqual([], payload["forbidden_paths"])

    def test_rejects_any_dispatch_write_outside_control_pair_and_download(self):
        temporary, repo, base = self._repo_at_base()
        with temporary:
            (repo / "README.md").write_text("not a dispatch write\n", encoding="utf-8")
            self._commit(repo, "bad dispatch")
            result = self._guard(repo, base)
            self.assertNotEqual(0, result.returncode)
            payload = json.loads(result.stdout)
            self.assertEqual("FAIL", payload["status"])
            self.assertEqual(["README.md"], payload["forbidden_paths"])

    def test_allows_temporary_artifacts_after_dispatch_base(self):
        temporary, repo, base = self._repo_at_base()
        with temporary:
            (repo / "TEMPORARY").mkdir()
            (repo / "TEMPORARY" / "MANIFEST.csv").write_text("path,created_at,topic,artifact_type,purpose,source_or_basis,status\n", encoding="utf-8")
            self._commit(repo, "temporary dispatch artifact")
            result = self._guard(repo, base)
            self.assertEqual(0, result.returncode, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual("PASS", payload["status"])

    def test_rejects_missing_or_invalid_dispatch_base(self):
        temporary, repo, _ = self._repo_at_base()
        with temporary:
            result = self._guard(repo, "not-a-commit")
            self.assertNotEqual(0, result.returncode)
            payload = json.loads(result.stdout)
            self.assertEqual("INVALID_BASE", payload["status"])


if __name__ == "__main__":
    unittest.main()
