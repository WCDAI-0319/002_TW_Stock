import unittest

from tools.governance_contract_audit import CORE_RESERVED, audit


class GovernanceContractAuditTests(unittest.TestCase):
    def test_active_contract_requires_complete_scenarios_and_reserved_gate(self):
        with self.assertRaisesRegex(ValueError, "scenario_inventory"):
            audit({"status": "ACTIVE"})
        row = {"scenario": "bounded_fix", "classification": "PREAUTHORIZED", "actor": "Codex",
               "permitted_scope": "same Job", "guards": "tests", "evidence": "test result",
               "rollback": "backup", "escalation": "user if out of scope"}
        with self.assertRaisesRegex(ValueError, "reserved user gate"):
            audit({"status": "ACTIVE", "scenario_inventory": [row]})
        guarded = {"status": "ACTIVE", "scenario_inventory": [row, dict(row, scenario="Freeze", classification="RESERVED_USER_DECISION")]}
        with self.assertRaisesRegex(ValueError, "reserved_gates"):
            audit(guarded)
        guarded["reserved_gates"] = sorted(CORE_RESERVED)
        audit(guarded)

    def test_terminal_historical_contract_is_preserved(self):
        audit({"status": "COMPLETE"})


if __name__ == "__main__":
    unittest.main()
