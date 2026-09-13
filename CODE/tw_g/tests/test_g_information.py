import json
import unittest
from pathlib import Path

import pandas as pd

from CODE.tw_g.g_information import (
    assert_same_probe_hash,
    assert_candidate_freeze,
    assert_source_closure_ledger,
    available_on_next_decision,
    fit_train_standardizer,
    reject_2026,
)


class GInformationContractTest(unittest.TestCase):
    def test_reject_2026_rows(self):
        with self.assertRaises(ValueError):
            reject_2026(pd.Series(["2025-12-31", "2026-01-01"]))

    def test_release_is_not_available_until_next_decision(self):
        decisions = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-04"])
        self.assertEqual(available_on_next_decision(pd.Timestamp("2024-01-02 11:30"), decisions), pd.Timestamp("2024-01-03"))

    def test_candidate_freeze_rejects_more_than_four_per_family(self):
        rows = [{"family": "credit"} for _ in range(5)]
        with self.assertRaises(ValueError):
            assert_candidate_freeze(rows)

    def test_standardizer_uses_training_values_only(self):
        fitted = fit_train_standardizer(pd.Series([1.0, 2.0, 3.0]))
        self.assertEqual(fitted["median"], 2.0)
        self.assertGreater(fitted["scale"], 0)

    def test_same_protocol_gate_rejects_mixed_hashes(self):
        with self.assertRaises(ValueError):
            assert_same_probe_hash(["frozen", "different"])

    def test_closure_ledger_requires_exact_frozen_ids_and_terminal_states(self):
        rows = [
            {"candidate_id": "C1", "terminal_status": "HARD_BLOCKED"},
            {"candidate_id": "C2", "terminal_status": "CERTIFIED"},
        ]
        assert_source_closure_ledger(rows, {"C1", "C2"})
        with self.assertRaises(ValueError):
            assert_source_closure_ledger(rows, {"C1", "C3"})

    def test_closure_ledger_rejects_nonterminal_status(self):
        with self.assertRaises(ValueError):
            assert_source_closure_ledger(
                [{"candidate_id": "C1", "terminal_status": "PIT_UNVERIFIED"}],
                {"C1"},
            )

    def test_job55_closure_ledger_is_exact_and_replay_safe(self):
        root = Path(__file__).resolve().parents[3]
        ledger = json.loads(
            (root / "RESULTS" / "JOB55_G5_SOURCE_PIT_CLOSURE_LEDGER_20260913.json").read_text(encoding="utf-8")
        )
        rows = ledger["rows"]
        assert_source_closure_ledger(rows, {"C1", "C2", "C3", "C4", "P1", "P2", "P3", "P4", "G1", "G2", "G3", "G4", "M1", "M2", "M3", "M4"})
        self.assertEqual(sum(row["terminal_status"] == "CERTIFIED" for row in rows), 0)
        self.assertTrue(all(not row["uses_2026"] for row in rows))
        self.assertTrue(all(row["replay"]["status"] == "NOT_MATERIALIZED" for row in rows))


if __name__ == "__main__":
    unittest.main()
