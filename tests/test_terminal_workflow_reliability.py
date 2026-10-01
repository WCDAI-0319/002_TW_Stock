import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools.remote_governance_verification import resolve_auth_token
from tests.test_jev_checkpoints import complete_manifest
from tests import test_model_version_audit as model_fixtures


ROOT = Path(__file__).resolve().parents[1]
TERMINAL_EVIDENCE = ROOT / "tools" / "validate_terminal_evidence.ps1"
FINALIZER = ROOT / "tools" / "finalize_dispatch.ps1"
ACK_DISPATCH = ROOT / "tools" / "ack_dispatch.ps1"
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

    def test_routed_terminal_task_requires_audited_jev_checkpoint_manifest(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            (repo / "tools" / ".runtime" / "codex").mkdir(parents=True)
            (repo / "CENTRAL").mkdir()
            (repo / "RESULTS").mkdir()
            shutil.copy2(ROOT / "tools" / "jev_checkpoints.py", repo / "tools" / "jev_checkpoints.py")
            shutil.copy2(ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json", repo / "CENTRAL" / "SKILL_ROUTING_POLICY.json")
            (repo / "tools" / ".runtime" / "codex" / "CODEX_INPUT.md").write_text(
                f"task_id: {TASK_ID}\ntask_class: research_data\n", encoding="utf-8"
            )
            evidence = repo / "RESULTS" / "evidence.md"
            evidence.write_text(f"Task: {TASK_ID}\nStatus: COMPLETE\n", encoding="utf-8")

            result = self._validate(repo, evidence)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("NOT_TERMINAL:jev_checkpoint_manifest_missing", result.stderr + result.stdout)

    def test_valid_jev_manifest_passes_terminal_evidence_audit(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            (repo / "tools" / ".runtime" / "codex").mkdir(parents=True)
            (repo / "CENTRAL").mkdir()
            (repo / "RESULTS").mkdir()
            shutil.copy2(ROOT / "tools" / "jev_checkpoints.py", repo / "tools" / "jev_checkpoints.py")
            shutil.copy2(ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json", repo / "CENTRAL" / "SKILL_ROUTING_POLICY.json")
            (repo / "tools" / ".runtime" / "codex" / "CODEX_INPUT.md").write_text(
                f"task_id: {TASK_ID}\ntask_class: research_data\n", encoding="utf-8"
            )
            (repo / "RESULTS" / "checkpoints.json").write_text(json.dumps(complete_manifest()), encoding="utf-8")
            evidence = repo / "RESULTS" / "evidence.md"
            evidence.write_text(
                f"Task: {TASK_ID}\nStatus: COMPLETE\njev_checkpoint_manifest: RESULTS/checkpoints.json\n",
                encoding="utf-8",
            )

            result = self._validate(repo, evidence)

            self.assertEqual(0, result.returncode, result.stderr + result.stdout)
            self.assertIn("PASS", result.stdout)

    def test_terminal_status_token_passes_when_status_validator_passes(self):
        current_task_id = "JOB2A3-TWG-TRUST-POLICY-RELAXATION-RECONCILIATION-20260919"
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            (repo / "CENTRAL").mkdir()
            (repo / "CENTRAL" / "CURRENT_STATUS.md").write_text(
                "Current terminal status: JOB2A3\n\n## Next Gate\nJOB2A3 is synchronized.\n",
                encoding="utf-8",
            )
            evidence = repo / "evidence.md"
            evidence.write_text(f"Task: {current_task_id}\nStatus: COMPLETE\n", encoding="utf-8")

            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(TERMINAL_EVIDENCE),
                    "-RepoPath", str(repo), "-Evidence", str(evidence),
                    "-TaskId", current_task_id, "-Status", "COMPLETE", "-TerminalStatusSyncToken", "JOB2A3",
                ],
                capture_output=True,
                text=True,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            self.assertIn("PASS", result.stdout)

    def test_every_terminal_ack_requires_exact_remote_governance_success(self):
        source = ACK_DISPATCH.read_text(encoding="utf-8")

        self.assertIn("if (-not $TestMode)", source)
        self.assertNotIn('if ($Status -eq "COMPLETE" -and -not $TestMode)', source)

    def test_terminal_model_reverse_guard_checks_exact_nested_task_and_missing_candidate_declaration(self):
        fixture = model_fixtures.ReverseModelCompletenessTests('test_registered_candidate_passes_and_preserves_freeze')
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.install_authority()
        fixture.write('MODEL/ARCHITECTURE.md',
                      'Architecture Version: `TEST`\n<!-- FUNCTIONAL_MODULE_LANES: {"Sizing":["Core"]} -->\n')
        fixture.write('MODEL/LATEST_MODEL.md', '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n'
                      '<!-- ARCHITECTURE_VERSION: TEST -->\n| Sizing | `' + fixture.v3 + '` |\n')
        fixture.write('DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv', 'dependency_id,role,consumer_scopes\n')
        (fixture.root / 'tools').mkdir()
        for name in ('model_version_audit.py', 'model_lifecycle_audit.py', 'module_dependency_audit.py'):
            shutil.copy2(ROOT / 'tools' / name, fixture.root / 'tools' / name)
        command = ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(TERMINAL_EVIDENCE),
                   '-RepoPath', str(fixture.root), '-Evidence', 'RESULTS/report.md', '-TaskId', 'TASK', '-Status', 'COMPLETE']
        valid = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)
        fixture.manifest.pop('model_lifecycle')
        fixture.write_json(fixture.scope['terminal_manifest'], fixture.manifest)
        missing = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(0, missing.returncode)
        self.assertIn('NOT_TERMINAL:model_lifecycle_completeness', missing.stdout + missing.stderr)
        self.assertIn('MISSING_MODEL_LIFECYCLE_DECLARATION', missing.stdout + missing.stderr)


class FinalizerArchitectureReviewStateTests(unittest.TestCase):
    task_id = "GOV76B-FINALIZER-ROUTE-METADATA-TEST"

    @staticmethod
    def _git(root: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        return result.stdout.strip()

    def _fixture(self, include_route_metadata: bool, complete_ack: bool = True) -> tuple[tempfile.TemporaryDirectory, Path, str]:
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name) / "repo"
        self._git(root.parent, "init", "--bare", "--initial-branch=main", str(root.parent / "origin.git"))
        self._git(root.parent / "origin.git", "config", "core.logAllRefUpdates", "true")
        self._git(root.parent, "clone", str(root.parent / "origin.git"), str(root))
        self._git(root, "config", "user.email", "test@example.invalid")
        self._git(root, "config", "user.name", "terminal workflow test")
        tools = root / "tools"
        central = root / "CENTRAL"
        results = root / "RESULTS"
        tools.mkdir(parents=True)
        central.mkdir()
        results.mkdir()
        shutil.copy2(FINALIZER, tools / "finalize_dispatch.ps1")
        shutil.copy2(ROOT / "tools/exact_git_push.ps1", tools / "exact_git_push.ps1")
        shutil.copy2(ROOT / 'tools/execution_readiness.py', tools / 'execution_readiness.py')
        shutil.copy2(ROOT / "tools" / "skill_router.py", tools / "skill_router.py")
        (tools / "validate_terminal_evidence.ps1").write_text("'PASS'\n", encoding="utf-8")
        ack_script = (
            "param()\n"
            "git checkout gpt-dispatch | Out-Null\n"
            "$input = (Get-Content CENTRAL/CODEX_INPUT.md) -replace '^status:\\s*READY$', 'status: COMPLETE'\n"
            "$state = (Get-Content CENTRAL/CODEX_JOB_STATE.md) -replace '^status:\\s*RUNNING$', 'status: COMPLETE'\n"
            "[System.IO.File]::WriteAllLines((Join-Path (Get-Location) 'CENTRAL/CODEX_INPUT.md'), [string[]]$input)\n"
            "[System.IO.File]::WriteAllLines((Join-Path (Get-Location) 'CENTRAL/CODEX_JOB_STATE.md'), [string[]]$state)\n"
            "git add CENTRAL; git commit -m 'ack stub' | Out-Null; git push origin gpt-dispatch | Out-Null\n"
            "git checkout main | Out-Null\n"
        )
        (tools / "ack_dispatch.ps1").write_text(ack_script if complete_ack else "param()\n", encoding="utf-8")
        shutil.copy2(ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json", central / "SKILL_ROUTING_POLICY.json")
        (central / "ARCHITECTURE_REVIEW_STATE.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "last_architecture_review_at": None,
                    "qualifying_dispatch_count_since_review": 0,
                    "counted_task_ids_since_review": [],
                    "last_reviewed_roadmap_phase": None,
                    "last_architecture_review_task_id": None,
                    "last_architecture_review_main_sha": None,
                }
            ),
            encoding="utf-8",
        )
        (results / "evidence.md").write_text(
            "# evidence\n\nArchitecture findings\n\nNext-job plan\n",
            encoding="utf-8",
        )
        self._git(root, "add", ".")
        self._git(root, "commit", "-m", "base")
        self._git(root, "push", "origin", "main")
        base = self._git(root, "rev-parse", "HEAD")
        self._git(root, "checkout", "-b", "gpt-dispatch")
        input_text = (
            "status: READY\n"
            f"task_id: {self.task_id}\n"
            f"executor_thread_id: FINALIZER-FIXTURE\ndispatch_base_commit: {base}\n"
            f"execution_checkout: {root.as_posix()}\n"
            f"target_repo: {(root.parent/'origin.git').as_posix()}\n"
            "task_class: architecture_review\n"
            "mainline_job: JOB2\n"
        )
        (central / "CODEX_INPUT.md").write_text(input_text, encoding="utf-8")
        blob = self._git(root,'hash-object','CENTRAL/CODEX_INPUT.md')
        state_text = input_text.replace('status: READY','status: RUNNING') + f"running_main_base: {base}\nrunning_input_blob: {blob}\n"
        if include_route_metadata:
            state_text += "skill_route_class: architecture_review\nresolved_skill_chain: global:improve-codebase-architecture\n"
        (central / "CODEX_JOB_STATE.md").write_text(state_text, encoding="utf-8")
        self._git(root, "add", "CENTRAL")
        self._git(root, "commit", "-m", "running dispatch")
        self._git(root, "push", "origin", "gpt-dispatch")
        self._git(root, "checkout", "main")
        runtime = tools / ".runtime" / "codex"
        runtime.mkdir(parents=True)
        (runtime / "CODEX_INPUT.md").write_text(input_text, encoding="utf-8")
        return temporary, root, base

    def _run_finalizer(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(root / "tools" / "finalize_dispatch.ps1"),
                "-TaskId", self.task_id,
                "-Status", "COMPLETE",
                "-Evidence", "RESULTS/evidence.md",
                "-InputBlob", self._git(root, 'rev-parse', 'origin/gpt-dispatch:CENTRAL/CODEX_INPUT.md'),
            ],
            cwd=root,
            capture_output=True,
            text=True,
        )

    def test_architecture_review_terminal_reset_and_sha_binding_use_multiline_running_metadata(self):
        temporary, root, _ = self._fixture(include_route_metadata=True)
        with temporary:
            result = self._run_finalizer(root)
            self.assertEqual(0, result.returncode, result.stderr + result.stdout)
            state = json.loads((root / "CENTRAL" / "ARCHITECTURE_REVIEW_STATE.json").read_text(encoding="utf-8"))
            self.assertIsNotNone(state["last_architecture_review_at"])
            self.assertEqual(0, state["qualifying_dispatch_count_since_review"])
            self.assertEqual([], state["counted_task_ids_since_review"])
            self.assertEqual("JOB2", state["last_reviewed_roadmap_phase"])
            self.assertEqual(self.task_id, state["last_architecture_review_task_id"])
            review_evidence_sha = self._git(root, "rev-parse", "HEAD^")
            self.assertEqual(review_evidence_sha, state["last_architecture_review_main_sha"])
            self._git(root, "merge-base", "--is-ancestor", state["last_architecture_review_main_sha"], "HEAD")

    def test_routed_running_task_missing_route_metadata_fails_closed(self):
        temporary, root, _ = self._fixture(include_route_metadata=False)
        with temporary:
            result = self._run_finalizer(root)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("NOT_TERMINAL:routed_running_state_missing_skill_route_class", result.stderr + result.stdout)

    def test_replaying_a_running_review_after_its_state_is_bound_does_not_create_another_binding_commit(self):
        temporary, root, _ = self._fixture(include_route_metadata=True, complete_ack=False)
        with temporary:
            self.assertNotEqual(0, self._run_finalizer(root).returncode)
            first_head = self._git(root, "rev-parse", "HEAD")
            self.assertNotEqual(0, self._run_finalizer(root).returncode)
            self.assertEqual(first_head, self._git(root, "rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
