import unittest

from tools.governance_audit import ROOT, audit


class GovernanceAuditTests(unittest.TestCase):
    def test_repository_governance_invariants(self):
        self.assertEqual(audit(ROOT), [])


if __name__ == "__main__":
    unittest.main()
