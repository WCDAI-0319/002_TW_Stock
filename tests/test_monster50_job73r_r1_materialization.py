import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from CODE.monster50.run_job73r_r1_challengers import (
    _post_freeze_diagnostic,
    materialize_frozen_candidate_streams,
)


ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = {
    challenger: ROOT / "DATA" / "derived" / "monster50_job1" / directory / "protocol_manifest.json"
    for challenger, directory in {
        "M50-A": "job73r_m50_a_20260914",
        "M50-B": "job73r_m50_b_20260914",
        "M50-C": "job73r_m50_c_20260914",
    }.items()
}


class Job73Rr1CandidateMaterializationTests(unittest.TestCase):
    def test_materializes_all_frozen_streams_before_returning(self):
        prior_dates = pd.bdate_range("2017-01-02", periods=252)
        rows = [
            {
                "date": str(date.date()), "code": f"{1100 + index:04d}",
                "industry_rs20": float(index), "stock_vs_ind20": float(index),
                "vol20": float(index), "ret60": float(index),
                "vol5_20": float(index), "ret20": float(index), "decision_time_only": True,
            }
            for index, date in enumerate(prior_dates, start=1)
        ]
        rows.append({
            "date": "2017-12-20", "code": "2330", "industry_rs20": 300.0,
            "stock_vs_ind20": 300.0, "vol20": 1.0, "ret60": 300.0,
            "vol5_20": 300.0, "ret20": 300.0, "decision_time_only": True,
        })
        snapshot = pd.DataFrame(rows)

        with tempfile.TemporaryDirectory() as temporary:
            artifacts = materialize_frozen_candidate_streams(
                snapshot,
                MANIFESTS,
                {name: Path(temporary) / name for name in MANIFESTS},
            )

            self.assertEqual(set(MANIFESTS), set(artifacts))
            for challenger, artifact in artifacts.items():
                self.assertTrue((Path(temporary) / challenger / "candidates_2017_2025.csv").is_file())
                self.assertEqual(challenger, artifact["challenger"])
                self.assertGreaterEqual(artifact["row_count"], 0)

    def test_post_freeze_join_normalizes_candidate_csv_dates(self):
        dates = pd.bdate_range("2020-01-02", periods=21)
        market = pd.DataFrame({
            "date": dates,
            "code": ["2330"] * len(dates),
            "open": [100.0] * len(dates),
            "high": [100.0] * len(dates),
        })
        candidates = pd.DataFrame([{
            "date": str(dates[0].date()), "code": "2330", "entry_tier": "M50_A_COMPOSITE_RANK",
        }])
        labels = pd.DataFrame([{
            "date": dates[0], "code": "2330", "label_hit_50pct": True,
        }])
        missing_events = pd.DataFrame(columns=["event_date", "code", "event_accounting_status"])
        with tempfile.TemporaryDirectory() as temporary, patch(
            "CODE.monster50.run_job73r_r1_challengers.DERIVED_ROOT", Path(temporary)
        ):
            (Path(temporary) / "job73r_m50_a_20260914").mkdir()
            diagnostic, admissible = _post_freeze_diagnostic(
                "M50-A", candidates, market, labels, missing_events, {"candidate_stream_sha256": "test"},
            )
        self.assertEqual(1, diagnostic["ca_admissible_candidate_label_path_count"])
        self.assertEqual(1, len(admissible))


if __name__ == "__main__":
    unittest.main()
