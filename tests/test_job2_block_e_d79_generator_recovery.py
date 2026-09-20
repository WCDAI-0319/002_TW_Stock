import unittest

import pandas as pd

from CODE.research.recover_job2_block_e_d79_signal_state import recover_states


class D79GeneratorRecoveryTests(unittest.TestCase):
    def test_recovers_d31_tier_then_uses_only_prior_memory(self):
        frozen = pd.DataFrame(
            {
                "lane": ["MONSTER50", "MONSTER50", "MONSTER50"],
                "tier": ["RADAR", "RADAR", "RADAR"],
                "selector_id": ["B_PARENT_REFERENCE"] * 3,
                "signal_date": pd.to_datetime(["2020-01-02", "2020-01-07", "2020-02-10"]),
                "entry_date": pd.to_datetime(["2020-01-03", "2020-01-08", "2020-02-11"]),
                "exit_date": pd.to_datetime(["2020-01-06", "2020-01-20", "2020-02-20"]),
                "code": ["0050"] * 3,
                "realized_return": [-0.10, 0.10, 0.10],
            }
        )
        d31 = pd.DataFrame(
            {
                "date": pd.to_datetime(["2020-01-02", "2020-01-07", "2020-02-10"]),
                "code": ["0050"] * 3,
                "entry_tier": ["WEAK_RESEARCH"] * 3,
                "decision_time_only": [True] * 3,
            }
        )
        rapid = pd.DataFrame(columns=["selector", "date", "code"])
        recovered = recover_states(frozen, d31, rapid)
        self.assertEqual(["WEAK_IGNITION"] * 3, recovered.entry_tier.tolist())
        self.assertEqual([0, 1, 0], recovered.prior_same_key_count_10d.tolist())
        self.assertTrue(recovered.prior_closed_code_losses_60d.isna().all())
        self.assertTrue(recovered.entry_strength.eq("weak").all())

    def test_recovers_only_stream_confirmed_rapid_core_and_leaves_radar_unresolved(self):
        frozen = pd.DataFrame(
            {
                "lane": ["RAPID20", "RAPID20", "RAPID20"],
                "tier": ["CORE", "HIGH_PRECISION", "RADAR"],
                "selector_id": ["REFINE_S_R0.450_V2.500_D36_ON", "W_V2.100_R0.750_D36_ON", "D93_8_PARENT_UNCAPPED"],
                "signal_date": pd.to_datetime(["2020-01-02", "2020-01-02", "2020-01-02"]),
                "entry_date": pd.to_datetime(["2020-01-03", "2020-01-03", "2020-01-03"]),
                "exit_date": pd.to_datetime(["2020-01-10", "2020-01-10", "2020-01-10"]),
                "code": ["1234", "2468", "5678"],
                "realized_return": [0.1, 0.1, 0.1],
            }
        )
        d31 = pd.DataFrame(columns=["date", "code", "entry_tier", "decision_time_only"])
        rapid = pd.DataFrame({"selector": ["REFINE_S_R0.450_V2.500_D36_ON", "REFINE_W_V2.100_R0.750_D36_ON", "D93_8_PARENT_UNCAPPED"], "date": pd.to_datetime(["2020-01-02", "2020-01-02", "2020-01-02"]), "code": ["1234", "2468", "5678"]})
        recovered = recover_states(frozen, d31, rapid)
        self.assertEqual("STRONG_IGNITION", recovered.loc[0, "entry_tier"])
        self.assertEqual("strong", recovered.loc[0, "entry_strength"])
        self.assertEqual("WEAK_IGNITION", recovered.loc[1, "entry_tier"])
        self.assertEqual("UNRESOLVED", recovered.loc[2, "state_resolution"])

    def test_does_not_use_rapid_high_alias_when_the_archived_stream_is_incomplete(self):
        frozen = pd.DataFrame(
            {
                "lane": ["RAPID20", "RAPID20"],
                "tier": ["HIGH_PRECISION", "HIGH_PRECISION"],
                "selector_id": ["W_V2.100_R0.750_D36_ON"] * 2,
                "signal_date": pd.to_datetime(["2020-01-02", "2020-01-03"]),
                "entry_date": pd.to_datetime(["2020-01-03", "2020-01-06"]),
                "exit_date": pd.to_datetime(["2020-01-10", "2020-01-13"]),
                "code": ["2468", "9999"],
            }
        )
        d31 = pd.DataFrame(columns=["date", "code", "entry_tier", "decision_time_only"])
        rapid = pd.DataFrame(
            {
                "selector": ["REFINE_W_V2.100_R0.750_D36_ON"],
                "date": pd.to_datetime(["2020-01-02"]),
                "code": ["2468"],
            }
        )
        recovered = recover_states(frozen, d31, rapid)
        self.assertTrue(recovered.state_resolution.eq("UNRESOLVED").all())


if __name__ == "__main__":
    unittest.main()
