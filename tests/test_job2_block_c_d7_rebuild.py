import unittest

from CODE.research.rebuild_job2_block_c_d7 import rebuild_row


def row(**overrides):
    values = {"date": "2020-03-19", "tw50_ret_1d": "-0.04", "tw50_ret_2d": "-0.05", "tw50_ret_3d": "-0.06", "tw50_vol20": "0.02", "tw50_close_location": "0.2", "advancer_ratio": "0.1", "decliner_ratio": "0.8", "up_volume_ratio": "0.1", "down_volume_ratio": "0.8"}
    values.update(overrides); return values


class D7RebuildTests(unittest.TestCase):
    def test_stress_row_derives_stage_and_reduced_permission(self):
        rebuilt = rebuild_row(row())
        self.assertIn(rebuilt["stage"], {"EARLY_SYSTEMIC", "CASCADE", "CAPITULATION"})
        self.assertIn(rebuilt["candidate_permission"], {"0.75", "0.50"})

    def test_missing_feature_fails_closed_without_permission(self):
        rebuilt = rebuild_row(row(tw50_vol20=""))
        self.assertEqual("SOURCE_OR_WARMUP_MISSING", rebuilt["stage"])
        self.assertEqual("0.00", rebuilt["candidate_permission"])


if __name__ == "__main__":
    unittest.main()
