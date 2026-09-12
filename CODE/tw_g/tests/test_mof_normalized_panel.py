import tempfile
import unittest
from pathlib import Path

from CODE.tw_g.run_historical_foundation import load_mof_normalized_panel


class MofNormalizedPanelTest(unittest.TestCase):
    def test_preserves_ntd_value_and_release_available_at(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "panel.csv"
            path.write_text(
                "observation_date,release_date,available_at,raw_value_ntd_million\n"
                "2017-01-01,2017-03-01,2017-03-02,757114.0\n",
                encoding="utf-8",
            )

            frame = load_mof_normalized_panel(path)

        self.assertEqual(frame.iloc[0]["sensor_id"], "P6.2")
        self.assertEqual(frame.iloc[0]["series_id"], "MOF_TOTAL_EXPORTS_NTD_MILLION")
        self.assertEqual(float(frame.iloc[0]["raw_value"]), 757114.0)
        self.assertEqual(str(frame.iloc[0]["available_at"])[:10], "2017-03-02")


if __name__ == "__main__":
    unittest.main()
