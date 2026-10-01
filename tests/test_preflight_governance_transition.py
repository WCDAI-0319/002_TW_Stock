import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ROOT / "tools" / "do_job_preflight.ps1"


class GovernanceTransitionPreflightTests(unittest.TestCase):
    def _git(self, repo: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
        return result.stdout.strip()

    def _commit(self, repo: Path, message: str) -> str:
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", message)
        return self._git(repo, "rev-parse", "HEAD")

    def _repo(
        self,
        *,
        mode: str = "GOVERNANCE_TRANSITION",
        contract_status: str = "COMPLETE",
        contract_job: str = "JOB3",
        authorization_job: str = "JOB3",
        dispatch_job: str = "JOB4",
        transition_from: str = "JOB3",
        transition_to: str = "JOB4",
        ingress_status: str = "USER_AUTHORIZED_TRANSITION",
        ingress_task_id: str = "TRANSITION-TEST",
        active_task_id: str | None = None,
        uses_2026: bool = False,
        prohibited_field: str | None = None,
        stale_base: bool = False,
        reopen_job: str = "JOB4",
        authority_2026: object = False,
        input_stale_base: bool = False,
        reopen_from: str | None = None,
        contract_task_id: str = "PRIOR",
    ) -> tuple[tempfile.TemporaryDirectory[str], Path, str]:
        temporary = tempfile.TemporaryDirectory()
        repo = Path(temporary.name)
        self._git(repo, "init", "-b", "main")
        self._git(repo, "config", "user.email", "test@example.invalid")
        self._git(repo, "config", "user.name", "Transition Test")
        (repo / "CENTRAL").mkdir()
        authorization = {
            "mainline_job": authorization_job,
            "uses_2026_outcomes": authority_2026,
            "freeze_authorized": False,
            "production_promotion_authorized": False,
            "quarantine_archive_deletion_authorized": False,
        }
        if active_task_id:
            authorization["active_task_id"] = active_task_id
            authorization["active_task_status"] = "ACTIVE"
        (repo / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").write_text(
            json.dumps(authorization), encoding="utf-8"
        )
        (repo / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").write_text(
            json.dumps(
                {
                    "task_id": contract_task_id,
                    "status": contract_status,
                    "mainline_job": contract_job,
                    "uses_2026_outcomes": authority_2026,
                }
            ),
            encoding="utf-8",
        )
        (repo / "CENTRAL" / "ROADMAP.md").write_text(
            "## Job 2 - Prior\n## Job 3 - General\n## Job 4 - Integration\n"
            "## Job 4.5 - Execution\n## Job 5 - Fine Tune\n",
            encoding="utf-8",
        )
        base = self._commit(repo, "base")
        remote = repo.parent / f"{repo.name}-origin.git"
        self._git(repo, "init", "--bare", str(remote))
        self._git(repo, "remote", "add", "origin", str(remote))
        self._git(repo, "push", "origin", "main")

        self._git(repo, "checkout", "-b", "gpt-dispatch")
        ingress_path = Path("DATA/Download/TRANSITION.md")
        (repo / ingress_path).parent.mkdir(parents=True)
        ingress = (
            "# Job transition authorization\n\n"
            f"status: {ingress_status}\n"
            f"task_id: {ingress_task_id}\n"
            f"authority_mode: {mode}\n"
            f"transition_from_job: {transition_from}\n"
            f"transition_to_job: {transition_to}\n"
            f"mainline_job: {dispatch_job}\n"
            f"reopen_job: {reopen_job}\n"
            "execution_scope: ROADMAP_JOB\n"
            f"uses_2026_outcomes: {str(uses_2026).lower()}\n"
            "\n## Authorized transition details\n"
        )
        if reopen_from is not None:
            ingress = ingress.replace("execution_scope: ROADMAP_JOB", f"reopen_from_job: {reopen_from}\nexecution_scope: ROADMAP_JOB")
        (repo / ingress_path).write_text(ingress, encoding="utf-8")
        declared_base = "0" * 40 if stale_base else base
        fields = [
            "status: READY",
            "task_id: TRANSITION-TEST",
            "target_repo: test/repo",
            "target_branch: main",
            f"dispatch_base_commit: {'0' * 40 if input_stale_base else declared_base}",
            f"mainline_job: {dispatch_job}",
            f"reopen_job: {reopen_job}",
            f"uses_2026_outcomes: {str(uses_2026).lower()}",
            "execution_scope: ROADMAP_JOB",
            "job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json",
            f"ingress: {ingress_path.as_posix()}",
        ]
        if mode:
            fields += [
                f"authority_mode: {mode}",
                f"transition_from_job: {transition_from}",
                f"transition_to_job: {transition_to}",
            ]
        if prohibited_field:
            fields.append(f"{prohibited_field}: true")
        if reopen_from is not None:
            fields.append(f"reopen_from_job: {reopen_from}")
        input_text = "\n".join(fields) + "\n"
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text(input_text, encoding="utf-8")
        input_blob = self._git(repo, "hash-object", "CENTRAL/CODEX_INPUT.md")
        state_fields = [
            "status: READY",
            "task_id: TRANSITION-TEST",
            "input_path: CENTRAL/CODEX_INPUT.md",
            f"input_hash_or_blob: {input_blob}",
            "target_repo: test/repo",
            "target_branch: main",
            f"dispatch_base_commit: {declared_base}",
            f"dispatch_parent_commit: {base}",
            f"mainline_job: {dispatch_job}",
            f"reopen_job: {reopen_job}",
            f"uses_2026_outcomes: {str(uses_2026).lower()}",
            "execution_scope: ROADMAP_JOB",
            "job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json",
            f"ingress: {ingress_path.as_posix()}",
        ]
        if mode:
            state_fields += [
                f"authority_mode: {mode}",
                f"transition_from_job: {transition_from}",
                f"transition_to_job: {transition_to}",
            ]
        if reopen_from is not None:
            state_fields.append(f"reopen_from_job: {reopen_from}")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text(
            "\n".join(state_fields) + "\n", encoding="utf-8"
        )
        self._commit(repo, "ready transition")
        self._git(repo, "push", "origin", "gpt-dispatch")
        self._git(repo, "checkout", "main")
        return temporary, repo, base

    def _preflight(self, repo: Path, base: str) -> tuple[int, dict]:
        result = subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                str(PREFLIGHT), "-RepoPath", str(repo), "-SkipPull", "-BeforeHead", base,
                "-TestMode",
            ],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        payload_line = next(
            line for line in reversed(result.stdout.splitlines()) if line.strip().startswith("{")
        )
        return result.returncode, json.loads(payload_line)

    def test_normal_ready_with_matching_active_contract_executes(self):
        temporary, repo, base = self._repo(
            mode="", contract_status="ACTIVE", contract_job="JOB3",
            authorization_job="JOB3", dispatch_job="JOB3",
            transition_from="JOB3", transition_to="JOB3",
            ingress_status="REFERENCE", ingress_task_id="TRANSITION-TEST",
        )
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_normal_ready_with_terminal_contract_stops(self):
        temporary, repo, base = self._repo(
            mode="", contract_status="COMPLETE", contract_job="JOB3",
            authorization_job="JOB3", dispatch_job="JOB3",
            transition_from="JOB3", transition_to="JOB3",
            ingress_status="REFERENCE", ingress_task_id="TRANSITION-TEST",
        )
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("active Job Contract", payload["reason"])

    def test_authorized_governance_transition_from_terminal_contract_executes(self):
        temporary, repo, base = self._repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_missing_or_incorrect_user_authorization_reference_stops(self):
        temporary, repo, base = self._repo(ingress_task_id="OTHER")
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("user authorization ingress", payload["reason"])

    def test_transition_from_mismatch_stops(self):
        temporary, repo, base = self._repo(transition_from="JOB2")
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("transition_from_job", payload["reason"])

    def test_illegal_transition_to_stops(self):
        temporary, repo, base = self._repo(dispatch_job="JOB5", transition_to="JOB5")
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("Roadmap-legal next phase", payload["reason"])

    def test_conflicting_active_task_stops(self):
        temporary, repo, base = self._repo(active_task_id="OTHER")
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("conflicting active task", payload["reason"])

    def test_2026_mismatch_stops(self):
        temporary, repo, base = self._repo(uses_2026=True)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("2026 authorization mismatch", payload["reason"])

    def test_transition_cannot_implicitly_authorize_prohibited_actions(self):
        for field in (
            "freeze_authorized",
            "production_promotion_authorized",
            "quarantine_archive_deletion_authorized",
        ):
            with self.subTest(field=field):
                temporary, repo, base = self._repo(prohibited_field=field)
                with temporary:
                    code, payload = self._preflight(repo, base)
                    self.assertNotEqual(0, code)
                    self.assertIn("prohibited authority", payload["reason"])

    def test_running_lock_precedes_target_job_canonical_mutation(self):
        temporary, repo, base = self._repo()
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            authorization = json.loads(
                (repo / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").read_text(encoding="utf-8")
            )
            contract = json.loads(
                (repo / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").read_text(encoding="utf-8")
            )
            self.assertEqual("JOB3", authorization["mainline_job"])
            self.assertEqual("COMPLETE", contract["status"])
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("status: RUNNING", state)

    def test_future_post_terminal_transition_needs_no_activation_commit(self):
        temporary, repo, base = self._repo(
            contract_job="JOB4", authorization_job="JOB4", dispatch_job="JOB4_5",
            transition_from="JOB4", transition_to="JOB4_5",
        )
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])

    def test_stale_dispatch_base_still_fails_closed(self):
        temporary, repo, base = self._repo(stale_base=True)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("dispatch_base_commit", payload["reason"])


if __name__ == "__main__":
    unittest.main()
