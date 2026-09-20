import unittest

import pandas as pd

from CODE.research.audit_job2_block_e_d79_lineage import audit


class D79LineageAuditTests(unittest.TestCase):
    def test_unreconciled_accepted_labels_do_not_become_frozen_inputs(self):
        frozen = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-02"]), "code": ["0050"], "lane": ["MONSTER50"], "tier": ["RADAR"], "entry_date": pd.to_datetime(["2020-01-03"])})
        job79 = frozen.assign(entry_tier="MONSTER50_RADAR")
        d73 = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-09"]), "entry_date": pd.to_datetime(["2020-01-10"]), "code": ["0050"], "lane": ["MONSTER50"], "entry_tier": ["STRONG_IGNITION"], "entry_strength": ["strong"], "prior_same_key_count_10d": [0], "prior_closed_code_losses_60d": [0]})
        rows, coverage, summary = audit(frozen, job79, d73)
        self.assertEqual(1, summary["job79_entry_tier_identity_matches"])
        self.assertEqual(0, summary["job79_entry_tier_d79_semantic_matches"])
        self.assertEqual(0, summary["d73_exact_identity_matches"])
        self.assertFalse(summary["m_score_evaluable"])
        self.assertEqual(0, rows.loc[rows.input == "entry_strength", "job79_identity_matched_rows"].iloc[0])
        self.assertEqual(1, coverage.job79_entry_tier_joined.iloc[0])

    def test_rejects_sealed_2026_inputs(self):
        frozen = pd.DataFrame({"signal_date": pd.to_datetime(["2026-01-02"]), "code": ["0050"], "lane": ["MONSTER50"], "tier": ["RADAR"], "entry_date": pd.to_datetime(["2026-01-03"])})
        with self.assertRaisesRegex(ValueError, "sealed"):
            audit(frozen, frozen.assign(entry_tier="MONSTER50_RADAR"), pd.DataFrame(columns=["signal_date", "entry_date", "code", "lane"] + ["entry_tier", "entry_strength", "prior_same_key_count_10d", "prior_closed_code_losses_60d"]))

    def test_policy_expansion_does_not_break_d73_identity_audit(self):
        frozen = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-02", "2020-01-02"]), "code": ["0050", "0050"], "lane": ["MONSTER50", "MONSTER50"], "tier": ["RADAR", "CORE"], "entry_date": pd.to_datetime(["2020-01-03", "2020-01-03"])})
        job79 = frozen.assign(entry_tier="MONSTER50_RADAR")
        d73 = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-09"]), "entry_date": pd.to_datetime(["2020-01-10"]), "code": ["0050"], "lane": ["MONSTER50"], "entry_tier": ["STRONG_IGNITION"], "entry_strength": ["strong"], "prior_same_key_count_10d": [0], "prior_closed_code_losses_60d": [0]})
        _, _, summary = audit(frozen, job79, d73)
        self.assertEqual(0, summary["d73_exact_identity_matches"])


if __name__ == "__main__":
    unittest.main()
