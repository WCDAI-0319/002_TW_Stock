import unittest

from tools.remote_governance_verification import classify_runs


class RemoteGovernanceVerificationTests(unittest.TestCase):
    sha = "a" * 40

    def workflow_run(self, status="completed", conclusion="success", sha=None, branch="main"):
        return {"id": 35112822959, "head_sha": sha or self.sha, "head_branch": branch, "status": status, "conclusion": conclusion}

    def test_accepts_exact_successful_main_workflow(self):
        result = classify_runs([self.workflow_run()], self.sha, "main")
        self.assertEqual("PASS", result["status"])

    def test_rejects_missing_exact_commit(self):
        result = classify_runs([self.workflow_run(sha="b" * 40)], self.sha, "main")
        self.assertEqual("REMOTE_WORKFLOW_MISSING", result["reason"])

    def test_rejects_pending_workflow(self):
        result = classify_runs([self.workflow_run(status="in_progress", conclusion=None)], self.sha, "main")
        self.assertEqual("REMOTE_WORKFLOW_PENDING", result["reason"])

    def test_rejects_failed_cancelled_or_wrong_branch_workflow(self):
        for run in (self.workflow_run(conclusion="failure"), self.workflow_run(conclusion="cancelled"), self.workflow_run(branch="feature")):
            result = classify_runs([run], self.sha, "main")
            self.assertNotEqual("PASS", result["status"])


if __name__ == "__main__":
    unittest.main()
