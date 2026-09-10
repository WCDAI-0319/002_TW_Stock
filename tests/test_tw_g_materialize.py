import unittest
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

import pandas as pd

from CODE.tw_g.materialize import build_fred_sensor_risks, materialize_foundation
from CODE.tw_g.calendar import load_legacy_taiwan_calendar
from CODE.tw_g.run_historical_foundation import source_hashes_verified
from CODE.tw_g.pit import canonical_frame_sha256


class HistoricalFoundationMaterializationTests(unittest.TestCase):
    def test_materialization_is_deterministic_and_keeps_subthreshold_coverage_informational(self):
        dates = pd.bdate_range("2017-01-02", periods=320).strftime("%Y-%m-%d").tolist()
        observations = pd.DataFrame(
            [
                {
                    "available_at": f"{date}T09:00:00+08:00",
                    "observation_date": date,
                    "pit_status": "PIT_CERTIFIED",
                    "quality_status": "OK",
                    "sensor_id": "P2.2",
                    "series_id": "BAA10Y",
                    "source_id": "FRED_GRAPH_CSV_PUBLIC",
                    "source_path_or_url": "fixture://baa10y",
                    "value": "3.5",
                    "vintage": "fixture",
                }
                for index, date in enumerate(dates)
            ]
        )
        observations.loc[len(observations)] = {
            "available_at": "2026-01-01T09:00:00+08:00",
            "observation_date": "2025-12-31",
            "pit_status": "PIT_CERTIFIED",
            "quality_status": "OK",
            "sensor_id": "P2.2",
            "series_id": "BAA10Y",
            "source_id": "FRED_GRAPH_CSV_PUBLIC",
            "source_path_or_url": "fixture://baa10y",
            "value": "9.9",
            "vintage": "fixture",
        }
        certification = pd.DataFrame(
            [
                {"pool": "P2", "sensor_id": "P2.2", "sensor_weight": "1.5", "sensor": "Baa spread"},
                {"pool": "P1", "sensor_id": "P1.1", "sensor_weight": "3.0", "sensor": "200dma"},
            ]
        )

        with TemporaryDirectory() as first_dir, TemporaryDirectory() as second_dir:
            first = materialize_foundation(
                decision_dates=dates,
                fred_l1=observations,
                certification=certification,
                output_dir=Path(first_dir),
                source_hashes={"fred_daily_l1_panel.csv": "abc", "calendar": "def"},
                source_evidence_verified=True,
            )
            second = materialize_foundation(
                decision_dates=dates,
                fred_l1=observations,
                certification=certification,
                output_dir=Path(second_dir),
                source_hashes={"fred_daily_l1_panel.csv": "abc", "calendar": "def"},
                source_evidence_verified=True,
            )

            ledger = pd.read_csv(first["daily_g_ledger"], keep_default_na=False)
            coverage = pd.read_csv(first["date_pool_coverage"])
            last_p2 = coverage[(coverage["decision_date"] == dates[-1]) & (coverage["pool"] == "P2")].iloc[0]

            self.assertEqual(len(dates), len(ledger))
            self.assertEqual("NA", ledger.iloc[-1]["g_state"])
            self.assertFalse(bool(ledger.iloc[-1]["global_pit_source_ready"]))
            self.assertAlmostEqual(0.1, last_p2["valid_weight_coverage"])
            self.assertEqual("Informational", last_p2["confidence"])
            self.assertEqual(
                canonical_frame_sha256(pd.read_csv(first["daily_g_ledger"])),
                canonical_frame_sha256(pd.read_csv(second["daily_g_ledger"])),
            )
            summary = pd.read_csv(first["coverage_summary"])
            self.assertIn("mean_valid_weight_coverage", summary.columns)
            self.assertEqual({"P1", "P2", "P3", "P4", "P5", "P6", "P7"}, set(summary["pool"]))
            source_matrix = pd.read_csv(first["sensor_source_certification_matrix"])
            p2_2 = source_matrix[source_matrix["sensor_id"] == "P2.2"].iloc[0]
            self.assertNotIn("2026", p2_2["valid_to_available_at"])
            self.assertEqual("abc", p2_2["input_artifact_sha256"])
            self.assertEqual("BAA10Y", p2_2["actual_series_id"])
            self.assertEqual("Percent", p2_2["units"])

    def test_unverified_source_evidence_cannot_contribute_to_pool_coverage(self):
        dates = pd.bdate_range("2017-01-02", periods=320).strftime("%Y-%m-%d").tolist()
        observations = pd.DataFrame(
            [
                {
                    "available_at": f"{date}T09:00:00+08:00",
                    "observation_date": date,
                    "pit_status": "PIT_CERTIFIED",
                    "quality_status": "OK",
                    "sensor_id": "P2.2",
                    "series_id": "BAA10Y",
                    "source_id": "FRED_GRAPH_CSV_PUBLIC",
                    "source_path_or_url": "fixture://baa10y",
                    "value": "3.5",
                    "vintage": "fixture",
                }
                for date in dates
            ]
        )
        certification = pd.DataFrame(
            [{"pool": "P2", "sensor_id": "P2.2", "sensor_weight": "1.5", "sensor": "Baa spread"}]
        )

        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=dates,
                fred_l1=observations,
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={"fred_daily_l1_panel.csv": "untrusted"},
                source_evidence_verified=False,
            )
            coverage = pd.read_csv(files["date_pool_coverage"])

            self.assertEqual(0.0, coverage["valid_weight_coverage"].max())

    def test_wrong_series_id_cannot_impersonate_a_certified_sensor(self):
        observations = pd.DataFrame(
            [
                {
                    "available_at": "2020-01-03T09:00:00+08:00",
                    "observation_date": "2020-01-02",
                    "pit_status": "PIT_CERTIFIED",
                    "quality_status": "OK",
                    "sensor_id": "P2.2",
                    "series_id": "WRONG_SERIES",
                    "source_id": "FRED_GRAPH_CSV_PUBLIC",
                    "source_path_or_url": "fixture://wrong",
                    "value": "3.5",
                    "vintage": "fixture",
                }
            ]
        )

        self.assertTrue(build_fred_sensor_risks(observations).empty)

    def test_source_verification_requires_both_calendar_archive_hashes(self):
        hashes = {
            "fred_daily_l1_panel.csv": "a6e3f0a534b55fe8298c7339da5e0d6857f5d40f713332b94387ed3d5e21a1e2",
            "tw_g_source_certification_final.csv": "90645dda9b8e7908d69380580893d9151772ddf253b42c0ac55834874a46813e",
            "run_one_read_only/01_Raw_Market_2017_2021.zip": "1711dff8eed15fcc9493343d7cd0792ac856a3065d235746943bb57f020079ca",
        }

        self.assertFalse(source_hashes_verified(hashes))
        hashes["run_one_read_only/02_Raw_Market_2022_2025.zip"] = (
            "b4aaa9258bc351569c023f6ee896802c6000718cec7b79ef618116474f58277a"
        )
        self.assertTrue(source_hashes_verified(hashes))

    def test_calendar_reader_uses_nested_archives_without_extracting_them(self):
        with TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            inner = io.BytesIO()
            with zipfile.ZipFile(inner, "w") as annual:
                annual.writestr("yearly_2017.csv", "date,code,close\n20170103,2330,100\n20170104,2330,101\n")
            outer_path = root / "market.zip"
            with zipfile.ZipFile(outer_path, "w") as outer:
                outer.writestr("source/yearly_2017.zip", inner.getvalue())

            dates, hashes = load_legacy_taiwan_calendar([outer_path], [2017])

            self.assertEqual(["2017-01-03", "2017-01-04"], dates)
            self.assertEqual(64, len(hashes[outer_path.name]))


if __name__ == "__main__":
    unittest.main()
