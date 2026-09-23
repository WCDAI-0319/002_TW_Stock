import unittest

import pandas as pd

from CODE.research.merge_job3_exit_chunks import merge_exit_chunks


class ExitChunkMergeTests(unittest.TestCase):
    def test_merges_only_rows_with_stable_carrier_identity(self):
        base = pd.DataFrame(
            {
                "exit_date": ["2019-01-10", "2019-01-11"],
                "exit_price": [110.0, 120.0],
                "exit_reason": ["base", "base"],
                "holding_sessions": [5, 5],
                "realized_return": [0.10, 0.20],
            }
        )
        chunk = pd.DataFrame(
            {
                "_job3_carrier_row": [1],
                "exit_date": ["2019-01-05"],
                "exit_price": [95.0],
                "exit_reason": ["early"],
                "holding_sessions": [2],
                "realized_return": [-0.05],
                "yearly_reset_eligibility_exit_date": ["2019-01-11"],
            }
        )

        output = merge_exit_chunks(base, [chunk])

        self.assertEqual(output.exit_date.tolist(), ["2019-01-10", "2019-01-05"])
        self.assertEqual(output.yearly_reset_eligibility_exit_date.tolist(), ["2019-01-10", "2019-01-11"])


if __name__ == "__main__":
    unittest.main()
