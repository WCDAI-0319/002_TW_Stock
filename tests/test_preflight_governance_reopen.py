"""Same/prior-Job reopen through the real preflight/remote lock boundary."""
from pathlib import Path
import unittest
from tests import test_preflight_governance_transition as fixtures


class GovernanceReopenTests(unittest.TestCase):
    _git = fixtures.GovernanceTransitionPreflightTests._git
    _commit = fixtures.GovernanceTransitionPreflightTests._commit
    _preflight = fixtures.GovernanceTransitionPreflightTests._preflight

    def _repo(self, **kwargs):
        defaults = dict(mode="GOVERNANCE_REOPEN", contract_job="JOB4",
                        authorization_job="JOB4", dispatch_job="JOB4",
                        ingress_status="USER_AUTHORIZED_REOPEN")
        defaults.update(kwargs)
        return fixtures.GovernanceTransitionPreflightTests._repo(self, **defaults)

    def test_authorized_reopen_acquires_lock_without_activation_workaround(self):
        tmp, repo, base = self._repo()
        with tmp:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])
            self.assertEqual(base, self._git(repo, "rev-parse", "HEAD"))
            self.assertEqual("", self._git(repo, "status", "--porcelain", "--untracked-files=no"))
            state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("status: RUNNING", state)
            self.assertIn("authority_mode: GOVERNANCE_REOPEN", state)

    def test_invalid_reopens_leave_ready_and_main_unchanged(self):
        cases = [
            ({"ingress_status": "REFERENCE"}, "user authorization ingress"),
            ({"ingress_task_id": "OTHER"}, "user authorization ingress"),
            ({"reopen_job": ""}, "reopen_job"),
            ({"reopen_job": "JOB3"}, "reopen_job"),
            ({"authorization_job": "JOB3"}, "reopen_job"),
            ({"contract_status": "ACTIVE"}, "terminal, non-ACTIVE"),
            ({"active_task_id": "OTHER"}, "conflicting active task"),
            ({"uses_2026": True}, "2026 authorization mismatch"),
            ({"stale_base": True}, "dispatch_base_commit"),
            ({"input_stale_base": True}, "dispatch_base_commit"),
            ({"authority_2026": None}, "explicit JSON boolean false"),
            ({"authority_2026": 0}, "explicit JSON boolean false"),
            ({"authority_2026": "false"}, "explicit JSON boolean false"),
            ({"mode": "BYPASS"}, "unsupported authority_mode"),
        ]
        cases += [({"prohibited_field": field}, "prohibited authority") for field in (
            "freeze_authorized", "production_promotion_authorized",
            "quarantine_archive_deletion_authorized", "job4_5_authorized",
            "job5_authorized", "job6_authorized")]
        for kwargs, reason in cases:
            with self.subTest(**kwargs):
                tmp, repo, base = self._repo(**kwargs)
                with tmp:
                    code, payload = self._preflight(repo, base)
                    self.assertNotEqual(0, code, payload)
                    self.assertIn(reason, payload["reason"])
                    self.assertEqual(base, self._git(repo, "rev-parse", "HEAD"))
                    state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
                    self.assertIn("status: READY", state)

    def test_blocked_and_failed_contracts_can_reopen(self):
        for status in ("BLOCKED", "FAILED"):
            with self.subTest(status=status):
                tmp, repo, base = self._repo(contract_status=status)
                with tmp:
                    code, payload = self._preflight(repo, base)
                    self.assertEqual(0, code, payload)

    def _prior_repo(self, **kwargs):
        defaults = dict(contract_job="JOB4_5", authorization_job="JOB4_5",
                        dispatch_job="JOB4", reopen_job="JOB4", reopen_from="JOB4_5")
        defaults.update(kwargs)
        return self._repo(**defaults)

    def _change_ready(self, repo: Path, path: str, old: str, new: str):
        self._git(repo, "checkout", "gpt-dispatch")
        target = repo / path
        text = target.read_text(encoding="utf-8")
        self.assertIn(old, text)
        target.write_text(text.replace(old, new), encoding="utf-8")
        if path == "CENTRAL/CODEX_INPUT.md":
            state = repo / "CENTRAL/CODEX_JOB_STATE.md"
            import re
            state.write_text(re.sub(r"input_hash_or_blob: .*", "input_hash_or_blob: " +
                self._git(repo, "hash-object", path), state.read_text(encoding="utf-8")), encoding="utf-8")
        self._commit(repo, "negative authorization fixture")
        self._git(repo, "push", "origin", "gpt-dispatch")
        self._git(repo, "checkout", "main")

    def test_explicit_prior_job_reopen_locks_without_mutating_current_authority(self):
        tmp, repo, base = self._prior_repo()
        with tmp:
            before = {p: (repo / p).read_bytes() for p in (
                "CENTRAL/MAINLINE_AUTHORIZATION.json", "CENTRAL/ACTIVE_JOB_CONTRACT.json")}
            ready = self._git(repo, "rev-parse", "origin/gpt-dispatch")
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self.assertEqual("EXECUTE", payload["decision"])
            self.assertEqual(ready, self._git(repo, "rev-parse", "origin/gpt-dispatch^"))
            state = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("status: RUNNING", state)
            self.assertIn("reopen_from_job: JOB4_5", state)
            self.assertIn("reopen_job: JOB4", state)
            self.assertIn("running_main_base: " + base, state)
            self.assertEqual(base, self._git(repo, "rev-parse", "HEAD"))
            for path, raw in before.items():
                self.assertEqual(raw, (repo / path).read_bytes())
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("dispatch is RUNNING", payload["reason"])

    def test_prior_reopen_missing_wrong_stale_active_reserved_cases_preserve_exact_ready(self):
        cases = [
            ({"reopen_from": None}, "reopen_job"),
            ({"reopen_from": ""}, "reopen_job"),
            ({"reopen_from": "JOB3"}, "reopen_from_job"),
            ({"authorization_job": "JOB3"}, "reopen_from_job"),
            ({"contract_job": "JOB3"}, "reopen_from_job"),
            ({"dispatch_job": "JOB3", "reopen_job": "JOB3"}, "Roadmap-legal previous phase"),
            ({"dispatch_job": "JOB5", "reopen_job": "JOB5"}, "Roadmap-legal previous phase"),
            ({"dispatch_job": "JOB4", "reopen_job": "JOB3"}, "reopen_job"),
            ({"ingress_status": "REFERENCE"}, "user authorization ingress"),
            ({"ingress_task_id": "OTHER"}, "user authorization ingress"),
            ({"contract_status": "ACTIVE"}, "terminal, non-ACTIVE"),
            ({"active_task_id": "OTHER"}, "conflicting active task"),
            ({"uses_2026": True}, "2026 authorization mismatch"),
            ({"authority_2026": True}, "2026 authorization mismatch"),
            ({"authority_2026": "false"}, "explicit JSON boolean false"),
            ({"stale_base": True}, "dispatch_base_commit"),
            ({"input_stale_base": True}, "dispatch_base_commit"),
        ]
        cases += [({"prohibited_field": field}, "prohibited authority") for field in (
            "freeze_authorized", "production_promotion_authorized", "quarantine_archive_deletion_authorized",
            "job4_5_authorized", "job5_authorized", "job6_authorized")]
        for kwargs, reason in cases:
            with self.subTest(**kwargs):
                tmp, repo, base = self._prior_repo(**kwargs)
                with tmp:
                    ready = self._git(repo, "rev-parse", "origin/gpt-dispatch")
                    code, payload = self._preflight(repo, base)
                    self.assertNotEqual(0, code, payload)
                    self.assertIn(reason, payload["reason"])
                    self.assertEqual(ready, self._git(repo, "rev-parse", "origin/gpt-dispatch"))
                    self.assertEqual(base, self._git(repo, "rev-parse", "HEAD"))

    def test_prior_reopen_requires_identical_from_target_authorization(self):
        for path, old, new in (
            ("CENTRAL/CODEX_JOB_STATE.md", "reopen_from_job: JOB4_5", "reopen_from_job: JOB3"),
            ("DATA/Download/TRANSITION.md", "reopen_from_job: JOB4_5", "reopen_from_job: JOB3"),
            ("DATA/Download/TRANSITION.md", "reopen_from_job: JOB4_5", ""),
            ("DATA/Download/TRANSITION.md", "reopen_job: JOB4", "reopen_job: JOB3"),
            ("CENTRAL/CODEX_JOB_STATE.md", "reopen_from_job: JOB4_5", "reopen_from_job: job4_5"),
            ("DATA/Download/TRANSITION.md", "reopen_from_job: JOB4_5", "reopen_from_job: job4_5"),
            ("DATA/Download/TRANSITION.md", "task_id: TRANSITION-TEST", "task_id: TRANSITION-test"),
        ):
            with self.subTest(path=path, new=new):
                tmp, repo, base = self._prior_repo()
                with tmp:
                    self._change_ready(repo, path, old, new)
                    ready = self._git(repo, "rev-parse", "origin/gpt-dispatch")
                    code, payload = self._preflight(repo, base)
                    self.assertNotEqual(0, code, payload)
                    self.assertIn("GOVERNANCE_REOPEN", payload["reason"])
                    self.assertEqual(ready, self._git(repo, "rev-parse", "origin/gpt-dispatch"))

    def test_same_job_explicit_from_cannot_silently_change_current_job(self):
        tmp, repo, base = self._repo(reopen_from="JOB3")
        with tmp:
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code, payload)
            self.assertIn("reopen_from_job", payload["reason"])

    def test_duplicate_from_job_ingress_is_ambiguous_and_preserves_ready(self):
        tmp, repo, base = self._prior_repo()
        with tmp:
            self._change_ready(repo, "DATA/Download/TRANSITION.md", "reopen_from_job: JOB4_5",
                               "reopen_from_job: JOB3\nreopen_from_job: JOB4_5")
            ready = self._git(repo, "rev-parse", "origin/gpt-dispatch")
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code, payload)
            self.assertIn("duplicate ingress metadata", payload["reason"])
            self.assertEqual(ready, self._git(repo, "rev-parse", "origin/gpt-dispatch"))

    def test_prior_reopen_reserved_flags_in_each_bound_record_stop(self):
        for path in ("CENTRAL/CODEX_JOB_STATE.md", "DATA/Download/TRANSITION.md"):
            with self.subTest(path=path):
                tmp, repo, base = self._prior_repo()
                with tmp:
                    self._change_ready(repo, path, "reopen_job: JOB4", "reopen_job: JOB4\nproduction_promotion_authorized: true")
                    ready = self._git(repo, "rev-parse", "origin/gpt-dispatch")
                    code, payload = self._preflight(repo, base)
                    self.assertNotEqual(0, code, payload)
                    self.assertIn("prohibited authority", payload["reason"])
                    self.assertEqual(ready, self._git(repo, "rev-parse", "origin/gpt-dispatch"))

    def test_consumed_terminal_task_authorization_cannot_be_rearmed(self):
        for prior in (False, True):
            with self.subTest(prior=prior):
                create = self._prior_repo if prior else self._repo
                tmp, repo, base = create(contract_task_id="TRANSITION-TEST")
                with tmp:
                    ready = self._git(repo, "rev-parse", "origin/gpt-dispatch")
                    code, payload = self._preflight(repo, base)
                    self.assertNotEqual(0, code, payload)
                    self.assertIn("already consumed", payload["reason"])
                    self.assertEqual(ready, self._git(repo, "rev-parse", "origin/gpt-dispatch"))
                    self.assertEqual(base, self._git(repo, "rev-parse", "HEAD"))


if __name__ == "__main__":
    unittest.main()
