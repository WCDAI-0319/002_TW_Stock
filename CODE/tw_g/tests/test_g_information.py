import unittest

import pandas as pd

from CODE.tw_g.g_information import (
    assert_same_probe_hash,
    assert_candidate_freeze,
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


if __name__ == "__main__":
    unittest.main()
