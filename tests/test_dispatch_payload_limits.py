import csv
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ROOT / "tools" / "do_job_preflight.ps1"
ACK = ROOT / "tools" / "ack_dispatch.ps1"
EXECUTOR_STATUS = ROOT / "tools" / "set_executor_status.ps1"


class DispatchPayloadLimitTests(unittest.TestCase):
    def _git(self, repo: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
        return result.stdout.strip()

    def _commit(self, repo: Path, message: str) -> str:
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", message)
        return self._git(repo, "rev-parse", "HEAD")

    def _dispatch_repo(self, *, input_padding: int = 0, state_padding: int = 0, handoff_body: str = "delta\n", use_skills: str = "", known_skill: bool = False, with_ingress: bool = True) -> tuple[tempfile.TemporaryDirectory[str], Path, str]:
        temporary = tempfile.TemporaryDirectory()
        repo = Path(temporary.name)
        self._git(repo, "init", "-b", "main")
        self._git(repo, "config", "user.email", "test@example.invalid")
        self._git(repo, "config", "user.name", "Payload Test")
        (repo / "CENTRAL").mkdir()
        (repo / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").write_text('{"mainline_job":"JOB1","uses_2026_outcomes":false}', encoding="utf-8")
        (repo / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").write_text(
            '{"task_id":"TEST","status":"ACTIVE","mainline_job":"JOB1","uses_2026_outcomes":false}',
            encoding="utf-8",
        )
        (repo / "DATA").mkdir(exist_ok=True)
        if with_ingress:
            (repo / "DATA" / "Download" / "ONE").mkdir(parents=True)
        if known_skill:
            (repo / "SKILLS" / "known").mkdir(parents=True)
            (repo / "SKILLS" / "known" / "SKILL.md").write_text("# Known skill\n", encoding="utf-8")
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text("status: COMPLETE\n", encoding="utf-8")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text("status: COMPLETE\n", encoding="utf-8")
        base = self._commit(repo, "base")
        remote = repo.parent / f"{repo.name}-origin.git"
        self._git(repo, "init", "--bare", str(remote))
        self._git(repo, "remote", "add", "origin", str(remote))
        self._git(repo, "push", "origin", "main")
        self._git(repo, "checkout", "-b", "gpt-dispatch")
        (repo / "TEMPORARY").mkdir(exist_ok=True)
        (repo / "TEMPORARY" / "proof.md").write_text(
            f"status: FEASIBLE\ntask_id: TEST\nevaluated_main_commit: {base}\n", encoding="utf-8"
        )
        (repo / "TEMPORARY" / "MANIFEST.csv").write_text(
            "task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status\n"
            f"TEST,{base},TEMPORARY/proof.md,2026-09-12,test,feasibility,fixture,fixture,TEMPORARY\n",
            encoding="utf-8",
        )
        input_text = (
            "status: READY\ntask_id: TEST\ntarget_branch: main\n"
            f"target_repo: {remote.as_posix()}\nexecution_checkout: {repo.as_posix()}\nexecutor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4\n"
            f"dispatch_base_commit: {base}\nmainline_job: JOB1\nuses_2026_outcomes: false\n"
            "job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json\n"
            + ("ingress: DATA/Download/ONE/HANDOFF.md\n" if with_ingress else "")
            + "feasibility_status: FEASIBLE\nfeasibility_ref: TEMPORARY/proof.md\n"
            + (f"use_skills: {use_skills}\n" if use_skills else "")
            + ("#" * input_padding)
        )
        input_path = repo / "CENTRAL" / "CODEX_INPUT.md"
        input_path.write_text(input_text, encoding="utf-8")
        blob = self._git(repo, "hash-object", "CENTRAL/CODEX_INPUT.md")
        state_text = (
            "status: READY\ntask_id: TEST\ninput_path: CENTRAL/CODEX_INPUT.md\n"
            f"input_hash_or_blob: {blob}\ntarget_repo: {remote.as_posix()}\ntarget_branch: main\ndispatch_base_commit: {base}\n"
            f"execution_checkout: {repo.as_posix()}\nexecutor_thread_id: 01a0f154-2339-7241-9c66-3f0c503c2df4\n"
        ) + ("#" * state_padding)
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text(state_text, encoding="utf-8")
        if with_ingress:
            (repo / "DATA" / "Download" / "ONE" / "HANDOFF.md").write_text(handoff_body, encoding="utf-8")
        self._commit(repo, "dispatch")
        self._git(repo, "push", "origin", "gpt-dispatch")
        self._git(repo, "checkout", "main")
        return temporary, repo, base

    def _preflight(self, repo: Path, base: str, *, test_mode: bool = True) -> tuple[int, dict]:
        command = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PREFLIGHT), "-RepoPath", str(repo), "-SkipPull", "-BeforeHead", base]
        if test_mode:
            command.append("-TestMode")
        result = subprocess.run(
            command,
            cwd=repo,
            capture_output=True,
            text=True,
        )
        return result.returncode, json.loads(result.stdout)

    def test_allows_dispatch_payloads_within_default_limits(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])
            self.assertTrue((repo / "tools" / ".runtime" / "codex" / "CODEX_INPUT.md").is_file())

    def test_allows_large_input_when_control_integrity_is_valid(self):
        temporary, repo, base = self._dispatch_repo(input_padding=2600)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_allows_large_state_when_control_integrity_is_valid(self):
        temporary, repo, base = self._dispatch_repo(state_padding=1300)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_allows_large_handoff_without_size_exception_ceremony(self):
        temporary, repo, base = self._dispatch_repo(handoff_body="x" * 5001)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_allows_large_handoff_with_optional_exception_reason(self):
        temporary, repo, base = self._dispatch_repo(handoff_body="payload_exception_reason: exact full-document replacement\n" + "x" * 5001)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_allows_a_declared_existing_skill(self):
        temporary, repo, base = self._dispatch_repo(use_skills="SKILLS/known/SKILL.md", known_skill=True)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_allows_a_missing_optional_skill_reference(self):
        temporary, repo, base = self._dispatch_repo(use_skills="SKILLS/missing/SKILL.md")
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_rejects_main_temporary_worktree_files(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            (repo / "TEMPORARY").mkdir()
            (repo / "TEMPORARY" / "MANIFEST.csv").write_text("path,created_at,topic,artifact_type,purpose,source_or_basis,status\n", encoding="utf-8")
            code, payload = self._preflight(repo, base, test_mode=False)
            self.assertNotEqual(0, code)
            self.assertIn("working tree dirty", payload["reason"])

    def test_managed_superseded_temporary_artifacts_do_not_block_preflight(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            scratch = repo / "TEMPORARY"
            scratch.mkdir()
            (scratch / "replay.csv").write_text("derived replay\n", encoding="utf-8")
            (scratch / "MANIFEST.csv").write_text(
                "task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status\n"
                f"OLD,{base},TEMPORARY/replay.csv,2026-09-12,test,replay,superseded fixture,fixture,SUPERSEDED\n",
                encoding="utf-8",
            )
            code, payload = self._preflight(repo, base, test_mode=False)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_managed_superseded_nested_temporary_artifacts_do_not_block_preflight_on_windows(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            scratch = repo / "TEMPORARY" / "nested"
            scratch.mkdir(parents=True)
            (scratch / "replay.csv").write_text("derived replay\n", encoding="utf-8")
            (repo / "TEMPORARY" / "MANIFEST.csv").write_text(
                "task_id,main_base_commit,path,created_at,topic,artifact_type,purpose,source_or_basis,status\n"
                f"OLD,{base},TEMPORARY/nested/replay.csv,2026-09-12,test,replay,superseded fixture,fixture,SUPERSEDED\n",
                encoding="utf-8",
            )
            code, payload = self._preflight(repo, base, test_mode=False)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_dirty_stop_reports_fresh_remote_dispatch_metadata(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            (repo / "unmanaged.txt").write_text("dirty\n", encoding="utf-8")
            code, payload = self._preflight(repo, base, test_mode=False)
            self.assertNotEqual(0, code)
            self.assertIn("working tree dirty", payload["reason"])
            self.assertEqual("TEST", payload["remote_task_id"])
            self.assertEqual("READY", payload["remote_dispatch_status"])

    def test_input_blob_mismatch_fails_closed(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            self._git(repo, "checkout", "gpt-dispatch")
            state_path = repo / "CENTRAL" / "CODEX_JOB_STATE.md"
            state = state_path.read_text(encoding="utf-8")
            state = state.replace(
                next(line for line in state.splitlines() if line.startswith("input_hash_or_blob:")),
                "input_hash_or_blob: 0000000000000000000000000000000000000000",
            )
            state_path.write_text(state, encoding="utf-8")
            self._commit(repo, "corrupt input binding")
            self._git(repo, "push", "origin", "gpt-dispatch")
            self._git(repo, "checkout", "main")
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("dispatch/state mismatch", payload["reason"])

    def test_detached_lifecycle_never_persists_active_after_control_returns(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            input_blob = self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md")
            for action, expected in (("INTERRUPT", "INTERRUPTED"), ("PENDING", "PENDING"), ("CONTINUE", "ACTIVE"), ("PENDING", "PENDING"), ("CONTINUE", "ACTIVE")):
                command = [
                    "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(EXECUTOR_STATUS),
                    "-RepoPath", str(repo), "-TaskId", "TEST", "-InputBlob", input_blob, "-Action", action,
                ]
                if action in ("PENDING", "INTERRUPT"):
                    command += ["-Reason", "fixture pause"]
                result = subprocess.run(
                    command,
                    cwd=repo, capture_output=True, text=True,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                self._git(repo, "fetch", "origin", "gpt-dispatch")
                state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
                self.assertIn("status: RUNNING", state)
                self.assertIn("executor_status: " + expected, state)

    def test_ack_completes_remote_transaction_once_without_leaving_main(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            self.assertEqual("main", self._git(repo, "branch", "--show-current"))
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ACK), "-RepoPath", str(repo), "-TaskId", "TEST", "-Status", "COMPLETE", "-InputBlob", payload["dispatch_head"] and self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"), "-TestMode"],
                cwd=repo, capture_output=True, text=True,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            remote_input = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md")
            self.assertEqual("COMPLETE", remote_input.split(":", 1)[1].strip().splitlines()[0])
            remote_state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertEqual("COMPLETE", remote_state.split(":", 1)[1].strip().splitlines()[0])
            remote_manifest = self._git(repo, "show", "origin/gpt-dispatch:TEMPORARY/MANIFEST.csv")
            manifest_row = next(csv.DictReader(remote_manifest.splitlines()))
            self.assertEqual("SUPERSEDED", manifest_row["status"])
            self.assertEqual("main", self._git(repo, "branch", "--show-current"))
            replay = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ACK), "-RepoPath", str(repo), "-TaskId", "TEST", "-Status", "COMPLETE", "-InputBlob", self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"), "-TestMode"],
                cwd=repo, capture_output=True, text=True,
            )
            self.assertNotEqual(0, replay.returncode)

    def test_ack_completes_a_dispatch_without_an_ingress_path(self):
        temporary, repo, base = self._dispatch_repo(with_ingress=False)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ACK), "-RepoPath", str(repo), "-TaskId", "TEST", "-Status", "COMPLETE", "-InputBlob", self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"), "-TestMode"],
                cwd=repo, capture_output=True, text=True,
            )
            self.assertEqual(0, result.returncode, result.stderr)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            self.assertIn("status: COMPLETE", self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md"))

    def test_blocked_ack_requires_task_bound_main_checkpoint_evidence(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            evidence = repo / "RESULTS" / "blocked.md"
            evidence.parent.mkdir()
            evidence.write_text("TEST\nBLOCKED\n", encoding="utf-8")
            evidence.write_text("TEST\nBLOCKED\n", encoding="utf-8")
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ACK), "-RepoPath", str(repo), "-TaskId", "TEST", "-Status", "BLOCKED", "-BlockerEvidence", "RESULTS/blocked.md", "-InputBlob", self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"), "-TestMode"],
                cwd=repo, capture_output=True, text=True,
            )
            self.assertNotEqual(0, result.returncode)
            self._git(repo, "add", "RESULTS/blocked.md")
            self._git(repo, "commit", "-m", "bind blocked evidence")
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ACK), "-RepoPath", str(repo), "-TaskId", "TEST", "-Status", "BLOCKED", "-BlockerEvidence", "RESULTS/blocked.md", "-InputBlob", self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"), "-TestMode"],
                cwd=repo, capture_output=True, text=True,
            )
            self.assertEqual(0, result.returncode, result.stderr)

    def test_failed_ack_requires_committed_evidence_and_then_terminalizes_remote_pair(self):
        temporary, repo, base = self._dispatch_repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code)
            evidence = repo / "RESULTS" / "failed.md"
            evidence.parent.mkdir()
            evidence.write_text("TEST\nFAILED\n", encoding="utf-8")
            command = [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ACK),
                "-RepoPath", str(repo), "-TaskId", "TEST", "-Status", "FAILED",
                "-BlockerEvidence", "RESULTS/failed.md", "-InputBlob",
                self._git(repo, "rev-parse", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"),
                "-TestMode",
            ]
            rejected = subprocess.run(command, cwd=repo, capture_output=True, text=True)
            self.assertNotEqual(0, rejected.returncode)
            self.assertIn("RUNNING", self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md"))
            self._git(repo, "add", "RESULTS/failed.md")
            self._git(repo, "commit", "-m", "bind failed evidence")
            accepted = subprocess.run(command, cwd=repo, capture_output=True, text=True)
            self.assertEqual(0, accepted.returncode, accepted.stderr)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            self.assertIn("status: FAILED", self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md"))
            self.assertIn("status: FAILED", self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md"))


if __name__ == "__main__":
    unittest.main()
