import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ROOT / "tools" / "do_job_preflight.ps1"
SCOPE_GUARD = ROOT / "tools" / "gpt_dispatch_write_scope.ps1"


class DispatchRunningLockTests(unittest.TestCase):
    def _git(self, repo: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
        return result.stdout.strip()

    def _commit(self, repo: Path, message: str) -> str:
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", message)
        return self._git(repo, "rev-parse", "HEAD")

    def _repo(self, execution_scope: str = "TASK") -> tuple[tempfile.TemporaryDirectory[str], Path, str]:
        temporary = tempfile.TemporaryDirectory()
        repo = Path(temporary.name)
        self._git(repo, "init", "-b", "main")
        self._git(repo, "config", "user.email", "test@example.invalid")
        self._git(repo, "config", "user.name", "Running Lock Test")
        (repo / "CENTRAL").mkdir()
        (repo / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").write_text(
            '{"mainline_job":"JOB1","uses_2026_outcomes":false}', encoding="utf-8"
        )
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text("status: COMPLETE\n", encoding="utf-8")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text("status: COMPLETE\n", encoding="utf-8")
        base = self._commit(repo, "base")
        remote = repo.parent / f"{repo.name}-origin.git"
        self._git(repo, "init", "--bare", str(remote))
        self._git(repo, "remote", "add", "origin", str(remote))
        self._git(repo, "push", "origin", "main")
        self._git(repo, "checkout", "-b", "gpt-dispatch")
        (repo / "DATA" / "Download" / "lock").mkdir(parents=True)
        inbox = (
            "status: READY\n"
            "task_id: RUNNING-LOCK-TEST\n"
            "target_repo: test/repo\n"
            "target_branch: main\n"
            f"dispatch_base_commit: {base}\n"
            "mainline_job: JOB1\n"
            "uses_2026_outcomes: false\n"
            f"execution_scope: {execution_scope}\n"
            "ingress: DATA/Download/lock/HANDOFF.md\n"
            + ("x" * 6000)
        )
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text(inbox, encoding="utf-8")
        blob = self._git(repo, "hash-object", "CENTRAL/CODEX_INPUT.md")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text(
            "status: READY\n"
            "task_id: RUNNING-LOCK-TEST\n"
            "input_path: CENTRAL/CODEX_INPUT.md\n"
            f"input_hash_or_blob: {blob}\n"
            f"dispatch_base_commit: {base}\n",
            encoding="utf-8",
        )
        (repo / "DATA" / "Download" / "lock" / "HANDOFF.md").write_text("y" * 6000, encoding="utf-8")
        self._commit(repo, "ready dispatch without feasibility")
        self._git(repo, "push", "origin", "gpt-dispatch")
        self._git(repo, "checkout", "main")
        return temporary, repo, base

    def _preflight(self, repo: Path, base: str) -> tuple[int, dict]:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(PREFLIGHT),
                "-RepoPath",
                str(repo),
                "-SkipPull",
                "-BeforeHead",
                base,
                "-TestMode",
            ],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        return result.returncode, json.loads(result.stdout)

    def test_ready_without_feasibility_or_payload_limits_becomes_running(self):
        temporary, repo, base = self._repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("status: RUNNING", state)
            self.assertIn("running_main_base: " + base, state)

    def test_running_state_rejects_second_preflight_without_rewriting_control_pair(self):
        temporary, repo, base = self._repo()
        with temporary:
            first_code, first = self._preflight(repo, base)
            self.assertEqual(0, first_code, first)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            before_input = self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md")
            before_state = self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            second_code, second = self._preflight(repo, base)
            self.assertNotEqual(0, second_code)
            self.assertIn("RUNNING", second["reason"])
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            self.assertEqual(before_input, self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"))
            self.assertEqual(before_state, self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md"))

    def test_task_owned_main_commit_does_not_self_stale_the_running_dispatch(self):
        temporary, repo, base = self._repo()
        with temporary:
            first_code, first = self._preflight(repo, base)
            self.assertEqual(0, first_code, first)
            (repo / "RESULTS").mkdir()
            (repo / "RESULTS" / "task-owned.md").write_text("legal task-owned checkpoint\n", encoding="utf-8")
            self._commit(repo, "legal task-owned main change")
            second_code, second = self._preflight(repo, base)
            self.assertNotEqual(0, second_code)
            self.assertIn("RUNNING", second["reason"])
            self.assertNotIn("dispatch_base_commit", second["reason"])
            self.assertEqual("main", self._git(repo, "branch", "--show-current"))

    def test_roadmap_job_scope_is_durably_recorded_with_the_running_lock(self):
        temporary, repo, base = self._repo("ROADMAP_JOB")
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("status: RUNNING", state)
            self.assertIn("execution_scope: ROADMAP_JOB", state)

    def test_write_scope_accepts_multiple_allowed_control_commits_after_declared_parent(self):
        temporary, repo, base = self._repo()
        with temporary:
            self._git(repo, "checkout", "gpt-dispatch")
            parent = self._git(repo, "rev-parse", "HEAD")
            (repo / "TEMPORARY").mkdir(exist_ok=True)
            (repo / "TEMPORARY" / "note.md").write_text("control scratch\n", encoding="utf-8")
            self._commit(repo, "temporary control metadata")
            (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text("status: READY\n", encoding="utf-8")
            head = self._commit(repo, "refresh dispatch state")
            result = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(SCOPE_GUARD),
                    "-RepoPath",
                    str(repo),
                    "-BaseCommit",
                    base,
                    "-DispatchParentCommit",
                    parent,
                    "-Head",
                    head,
                ],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("PASS", json.loads(result.stdout)["status"])


if __name__ == "__main__":
    unittest.main()
