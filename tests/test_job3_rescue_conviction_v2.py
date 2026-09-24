import unittest

import numpy as np
import pandas as pd

from CODE.research.build_job3_rescue_conviction_v2 import build_conviction_score_v2


class ConvictionScoreV2Tests(unittest.TestCase):
    def test_uses_only_decision_time_feature_percentiles_and_normalizes_cohort(self):
        rows = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-02"] * 2), "code": ["1111", "2222"], "current_cap": [.8, .8]})
        features = pd.DataFrame({"date": pd.to_datetime(["2020-01-02"] * 2), "code": ["1111", "2222"], "ret20": [.1, .2], "ret10": [.1, .2], "vol20": [.1, .2], "volume_ratio_5_20": [.1, .2]})
        actual = build_conviction_score_v2(rows, features)
        self.assertTrue(np.allclose(actual.conviction_score_v2, [.5, 1.0]))
        self.assertTrue(np.allclose(actual.m_score, [1.0, 1.5]))
        self.assertTrue(np.allclose(actual.allocation_fraction, [.32, .48]))

    def test_layer_ablation_accepts_a_positive_normalized_subfamily(self):
        rows = pd.DataFrame({"signal_date": pd.to_datetime(["2020-01-02"] * 2), "code": ["1111", "2222"], "current_cap": [.8, .8]})
        features = pd.DataFrame({"date": pd.to_datetime(["2020-01-02"] * 2), "code": ["1111", "2222"], "ret20": [.1, .2], "ret10": [.2, .1]})
        actual = build_conviction_score_v2(rows, features, weights={"ret20": .7, "ret10": .3})
        self.assertTrue(np.allclose(actual.conviction_score_v2, [.35 + .3, .7 + .15]))


if __name__ == "__main__":
    unittest.main()
