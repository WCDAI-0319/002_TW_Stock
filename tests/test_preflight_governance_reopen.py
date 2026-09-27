"""Same-Job reopen through the real preflight/remote lock boundary."""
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


if __name__ == "__main__":
    unittest.main()
