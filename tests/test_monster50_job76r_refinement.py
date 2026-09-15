import unittest
import pandas as pd
from CODE.monster50.job76r_refinement import attach_d20_inspired_multiplier


class Job76rRankTests(unittest.TestCase):
    def test_descending_rank_and_code_tie_break_map_to_exact_multiplier(self):
        rows = pd.DataFrame({"date": ["2025-01-02"] * 3, "industry_code": ["20", "10", "30"], "industry_rs20": [0.2, 0.2, 0.1]})
        ranked = attach_d20_inspired_multiplier(rows).sort_values("industry_code")
        self.assertEqual([1, 2, 3], ranked["d20_industry_rank"].tolist())
        self.assertEqual([1.10, 1.09, 1.08], ranked["d20_inspired_multiplier"].round(2).tolist())

    def test_rejects_2026(self):
        with self.assertRaisesRegex(ValueError, "2026"):
            attach_d20_inspired_multiplier(pd.DataFrame({"date": ["2026-01-02"], "industry_code": ["10"], "industry_rs20": [0.1]}))


if __name__ == "__main__":
    unittest.main()
