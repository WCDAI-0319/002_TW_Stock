import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / 'DATA' / 'derived' / 'job2_g_gate' / 'job2a_formal_twg_20260919'


class Job2AFormalGateEvidenceTests(unittest.TestCase):
    def setUp(self):
        with (DERIVED / 'sensor_formal_status.csv').open(encoding='utf-8', newline='') as handle:
            self.rows = list(csv.DictReader(handle))
        self.evaluation = json.loads((DERIVED / 'gate_evaluation.json').read_text(encoding='utf-8'))

    def test_historical_fail_and_forward_only_states_cannot_contribute(self):
        version = json.loads((ROOT / 'MODEL/modules/G_Market_Safety/V1/MODULE_VERSION.json').read_text(encoding='utf-8'))
        expected = set(version['reference_dependencies']['TW-G']) - {'TWG_STATE_ENGINE'}
        self.assertEqual(69, len(self.rows))
        self.assertEqual(expected, {row['dependency_id'] for row in self.rows})
        self.assertTrue(all(row['historical_status'] == 'HISTORICAL_FAIL' for row in self.rows))
        self.assertTrue(all(row['forward_status'] == 'FORWARD_PIT_CAPABLE_PENDING_EVIDENCE' for row in self.rows))
        self.assertTrue(all(row['formal_contribution'] == 'NO' for row in self.rows))

    def test_blocked_evidence_preserves_na_and_excludes_2026_outcomes(self):
        self.assertEqual('JOB2_G_GATE_BLOCKED', self.evaluation['gate_result'])
        self.assertEqual(0, self.evaluation['formal_contributing_sensor_count'])
        self.assertFalse(self.evaluation['formal_ledger_built'])
        self.assertEqual([], self.evaluation['prohibited_inputs']['alpha_or_future_inputs'])
        self.assertFalse(self.evaluation['prohibited_inputs']['uses_2026_strategy_outcomes'])


if __name__ == '__main__':
    unittest.main()
