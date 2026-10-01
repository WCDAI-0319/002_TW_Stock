import shutil
import subprocess
import tempfile
import unittest
import json
from pathlib import Path


from tools.job_controller import assess_job_progress, controller_metadata, validate_blocker_evidence_text


ROOT = Path(__file__).resolve().parents[1]


class JobScopedControllerTests(unittest.TestCase):
    def test_roadmap_job_keeps_one_running_transaction_across_complete_checkpoints(self):
        decision = assess_job_progress(
            "ROADMAP_JOB",
            [
                {"work_unit_id": "A1", "status": "COMPLETE"},
                {"work_unit_id": "A2", "status": "COMPLETE"},
            ],
        )

        self.assertEqual("RUNNING", decision["outer_status"])
        self.assertEqual("CONTINUE", decision["action"])
        self.assertFalse(decision["terminal_ack_required"])
        self.assertEqual(["A1", "A2"], decision["checkpoint_ids"])

    def test_blocked_path_with_an_actionable_alternative_cannot_terminalize_job(self):
        decision = assess_job_progress(
            "ROADMAP_JOB",
            [
                {
                    "work_unit_id": "P5.1",
                    "status": "BLOCKED_PATH",
                    "remaining_authorized_paths": ["P5.3 official chain"],
                }
            ],
        )

        self.assertEqual("RUNNING", decision["outer_status"])
        self.assertEqual("CONTINUE", decision["action"])
        self.assertFalse(decision["terminal_ack_required"])

    def test_outer_blocked_requires_an_alternatives_exhausted_evidence_matrix(self):
        incomplete = assess_job_progress(
            "ROADMAP_JOB",
            [{"work_unit_id": "P5.1", "status": "BLOCKED_PATH"}],
            blocker_evidence={"blocked_prerequisite": "P5 breadth"},
        )
        complete = assess_job_progress(
            "ROADMAP_JOB",
            [{"work_unit_id": "P5.1", "status": "BLOCKED_PATH"}],
            blocker_evidence={
                "blocked_prerequisite": "P5/P7 Candidate-B breadth",
                "attempted_paths": ["P5.1 MOPS replay"],
                "unattempted_paths": [{"path": "P5.3", "reason": "official endpoint unavailable"}],
                "required_evidence_to_unblock": "a reproducible official or authorized semantic-equivalent chain",
                "no_other_productive_path": True,
            },
        )

        self.assertEqual("RUNNING", incomplete["outer_status"])
        self.assertEqual("BLOCKED", complete["outer_status"])
        self.assertTrue(complete["terminal_ack_required"])

    def test_pending_is_limited_to_an_explicit_reserved_user_decision(self):
        decision = assess_job_progress(
            "ROADMAP_JOB",
            [],
            reserved_user_decision="Freeze",
            reserved_user_decisions=["Freeze"],
        )

        self.assertEqual("PENDING", decision["outer_status"])
        self.assertTrue(decision["terminal_ack_required"] is False)

    def test_task_scope_preserves_legacy_single_task_terminal_behavior(self):
        decision = assess_job_progress(
            "TASK",
            [{"work_unit_id": "legacy-task", "status": "COMPLETE"}],
        )

        self.assertEqual("COMPLETE", decision["outer_status"])
        self.assertTrue(decision["terminal_ack_required"])

    def test_controller_has_no_planner_daemon_or_separate_authority(self):
        metadata = controller_metadata()

        self.assertEqual(['CENTRAL/SPEC.md','CENTRAL/ROADMAP.md','CENTRAL/MAINLINE_AUTHORIZATION.json',
                          'CENTRAL/ACTIVE_JOB_CONTRACT.json','TASK_DELTA'], metadata["decision_envelope"])
        self.assertFalse(metadata["background_service"])
        self.assertFalse(metadata["coordinator_planning"])

    def test_outer_blocker_evidence_requires_every_exhaustion_section(self):
        partial = "## Blocked prerequisite\n\nP5/P7 breadth\n"
        empty_sections = "\n".join(
            [
                "## Blocked prerequisite",
                "## Attempted in-envelope paths",
                "## Unattempted paths and disposition",
                "## Exact evidence needed to unblock",
                "## No other productive in-envelope path",
            ]
        )
        complete = """## Blocked prerequisite

P5/P7 Candidate-B breadth

## Attempted in-envelope paths

- P5.1 official replay

## Unattempted paths and disposition

- P5.3: official endpoint is unavailable

## Exact evidence needed to unblock

A reproducible official or authorized semantic-equivalent chain.

## No other productive in-envelope path

All presently authorized paths are either exhausted or need unavailable external evidence.
"""

        self.assertFalse(validate_blocker_evidence_text(partial))
        self.assertFalse(validate_blocker_evidence_text(empty_sections))
        self.assertTrue(validate_blocker_evidence_text(complete))

    def test_finalizer_rejects_incomplete_roadmap_job_blocker_before_ack(self):
        def git(root: Path, *args: str) -> None:
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repo"
            remote = Path(temporary) / "origin.git"
            git(Path(temporary), "init", "--bare", "--initial-branch=main", str(remote))
            git(Path(temporary), "clone", str(remote), str(root))
            git(root, "config", "user.email", "test@example.invalid")
            git(root, "config", "user.name", "job controller test")
            (root / "CENTRAL").mkdir()
            (root / "RESULTS").mkdir()
            (root / "tools").mkdir()
            shutil.copy2(ROOT / "tools" / "finalize_dispatch.ps1", root / "tools" / "finalize_dispatch.ps1")
            shutil.copy2(ROOT / "tools" / "exact_git_push.ps1", root / "tools" / "exact_git_push.ps1")
            shutil.copy2(ROOT / "tools" / "job_controller.py", root / "tools" / "job_controller.py")
            (root / "tools" / "validate_terminal_evidence.ps1").write_text("'PASS'\n", encoding="utf-8")
            (root / "RESULTS" / "evidence.md").write_text("TASK\nBLOCKED\n", encoding="utf-8")
            git(root, "add", ".")
            git(root, "commit", "-m", "base")
            git(root, "push", "origin", "main")
            git(root, "checkout", "-b", "gpt-dispatch")
            (root / "CENTRAL" / "CODEX_INPUT.md").write_text(
                "status: READY\ntask_id: TASK\nexecution_scope: ROADMAP_JOB\n",
                encoding="utf-8",
            )
            (root / "CENTRAL" / "CODEX_JOB_STATE.md").write_text("status: RUNNING\ntask_id: TASK\n", encoding="utf-8")
            git(root, "add", "CENTRAL")
            git(root, "commit", "-m", "running")
            git(root, "push", "origin", "gpt-dispatch")
            git(root, "checkout", "main")

            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    str(root / "tools" / "finalize_dispatch.ps1"), "-TaskId", "TASK",
                    "-Status", "BLOCKED", "-Evidence", "RESULTS/evidence.md", "-InputBlob", "fixture",
                ],
                cwd=root,
                capture_output=True,
                text=True,
            )

            self.assertNotEqual(0, result.returncode)
            self.assertIn("NOT_TERMINAL:roadmap_job_blocker_evidence_incomplete", result.stderr + result.stdout)

    def test_active_authorities_define_job_scoped_continuation_without_a_daemon(self):
        contract = json.loads((ROOT / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").read_text(encoding="utf-8"))
        policy = (ROOT / "CENTRAL" / "WORKSPACE_POLICY.md").read_text(encoding="utf-8")

        self.assertEqual(3, contract['schema_version'])
        self.assertEqual('ROADMAP_JOB', contract['current_task']['execution_scope'])
        self.assertIn("Internal `COMPLETE` and `BLOCKED_PATH`", policy)
        self.assertIn("No daemon, watcher, background service", policy)


if __name__ == "__main__":
    unittest.main()
