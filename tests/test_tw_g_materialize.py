import unittest
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

import pandas as pd

from CODE.tw_g.materialize import (
    FINAL_G_SENSOR_CONTRACTS,
    build_fred_sensor_risks,
    materialize_foundation,
    permanent_conceptual_blanks,
)
from CODE.tw_g.calendar import load_legacy_taiwan_calendar
from CODE.tw_g.run_historical_foundation import (
    ALL_POOLS_TRUSTED_INPUT_SHA256,
    ROUND2_TRUSTED_INPUT_SHA256,
    all_pools_source_hashes_verified,
    historical_evidence_root,
    round2_source_hashes_verified,
    source_hashes_verified,
)
from CODE.tw_g.pit import canonical_frame_sha256


class HistoricalFoundationMaterializationTests(unittest.TestCase):
    def test_historical_evidence_root_is_archived_ingress(self):
        self.assertEqual(
            Path("HISTORY/ingress/tw_g_gpt_handoff_20260910/run_one"),
            historical_evidence_root(Path(".")),
        )

    def test_final_g_contract_register_covers_every_pending_concept_and_all_replacements(self):
        self.assertEqual(46, len(FINAL_G_SENSOR_CONTRACTS))
        self.assertEqual(
            {
                "P2.3R_OFR_FUNDING_STRESS_V1",
                "P3.9R_TAIFEX_PUTCALL_OI_V1",
                "P4.4bR_US2Y_MINUS_FED_TARGET_V1",
                "P5.2R_ACTUAL_EPS_MOMENTUM_BREADTH_V1",
                "P5.4R_PMI_ORDERS_OUTLOOK_V1",
                "P5.6R_ELECTRONIC_EXPORT_ORDER_STRENGTH_V1",
                "P5.7R_CAPEX_OVERBUILD_INTENSITY_V1",
                "P5.9R_RECEIVABLES_STRESS_V1",
                "P6.6R_CARD_SPEND_NMI_OUTLOOK_V1",
                "P6.7R_CREDIT_CARD_DELINQUENCY_V1",
                "P6.8R_BOUNCED_CHECK_STRESS_V1",
                "P7.10R_CORPORATE_LIQUIDITY_GAP_V1",
            },
            {
                contract["lineage_id"]
                for contract in FINAL_G_SENSOR_CONTRACTS.values()
                if contract["lineage_kind"] == "REPLACEMENT_V1"
            },
        )

    def test_p4_3_missing_source_does_not_resurrect_superseded_formula_ambiguity(self):
        certification = pd.DataFrame(
            [{"pool": "P4", "sensor_id": "P4.3", "sensor_weight": 1.5, "sensor": "real yield"}]
        )
        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=["2020-01-02"],
                fred_l1=pd.DataFrame(),
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={},
                source_evidence_verified=True,
            )
            matrix = pd.read_csv(files["sensor_source_certification_matrix"], keep_default_na=False)

            self.assertEqual("EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION", matrix.iloc[0]["actual_status"])
            self.assertEqual("ORIGINAL", matrix.iloc[0]["lineage_kind"])
            self.assertNotIn("coefficients", matrix.iloc[0]["actual_reason"])

    def test_round2_source_verification_requires_every_fixed_raw_artifact(self):
        hashes = dict(ROUND2_TRUSTED_INPUT_SHA256)

        self.assertTrue(round2_source_hashes_verified(hashes))
        hashes.pop(next(iter(ROUND2_TRUSTED_INPUT_SHA256)))
        self.assertFalse(round2_source_hashes_verified(hashes))
        hashes = dict(ROUND2_TRUSTED_INPUT_SHA256)
        hashes[next(iter(hashes))] = "wrong"
        self.assertFalse(round2_source_hashes_verified(hashes))

    def test_all_pool_source_verification_requires_fixed_call_loan_artifact(self):
        hashes = dict(ALL_POOLS_TRUSTED_INPUT_SHA256)

        self.assertTrue(all_pools_source_hashes_verified(hashes))
        hashes["cbc_call_loan_pages"] = "wrong"
        self.assertFalse(all_pools_source_hashes_verified(hashes))

    def test_final_g_contract_matrix_has_no_permanent_conceptual_blanks(self):
        certification = pd.DataFrame(
            [
                {"pool": "P2", "sensor_id": "P2.5", "sensor_weight": 3.0, "sensor": "margin"},
                {"pool": "P7", "sensor_id": "P7.1", "sensor_weight": 1.5, "sensor": "valuation"},
            ]
        )
        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=["2020-01-02"],
                fred_l1=pd.DataFrame(),
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={},
                source_evidence_verified=True,
            )
            matrix = pd.read_csv(files["sensor_source_certification_matrix"], keep_default_na=False)

        self.assertEqual(
            {
                "EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION",
            },
            set(matrix["actual_status"]),
        )
        self.assertEqual({"ORIGINAL"}, set(matrix["lineage_kind"]))
        self.assertEqual([], permanent_conceptual_blanks(matrix))
        self.assertNotIn("final_irreducible_na_matrix", files)

    def test_semantic_break_replacements_are_fail_closed_in_the_contract_matrix(self):
        certification = pd.DataFrame(
            [
                {"pool": "P2", "sensor_id": "P2.3", "sensor_weight": 2.0, "sensor": "funding"},
                {"pool": "P3", "sensor_id": "P3.9", "sensor_weight": 2.0, "sensor": "hedging"},
                {"pool": "P4", "sensor_id": "P4.4b", "sensor_weight": 0.9, "sensor": "forward policy"},
            ]
        )
        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=["2020-01-02"],
                fred_l1=pd.DataFrame(),
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={"final_g_contract_handoff": "handoff-hash"},
                source_evidence_verified=True,
            )
            matrix = pd.read_csv(files["sensor_source_certification_matrix"], keep_default_na=False)

        self.assertEqual(
            {
                "P2.3": "P2.3R_OFR_FUNDING_STRESS_V1",
                "P3.9": "P3.9",
                "P4.4b": "P4.4b",
            },
            dict(zip(matrix["sensor_id"], matrix["lineage_id"], strict=True)),
        )
        self.assertEqual("PROXY_ALLOWED", matrix.loc[matrix["sensor_id"].eq("P2.3"), "lineage_kind"].iloc[0])
        self.assertEqual(
            {"SEMANTIC_FAIL_CLOSED_NA"},
            set(matrix.loc[matrix["sensor_id"].isin(["P3.9", "P4.4b"]), "actual_status"]),
        )
        self.assertEqual([], permanent_conceptual_blanks(matrix))

    def test_new_fred_history_is_not_labeled_as_preserved_decision_time_panel(self):
        dates = pd.bdate_range("2018-01-02", periods=280).strftime("%Y-%m-%d").tolist()
        round2 = pd.DataFrame(
            {
                "sensor_id": "P3.7",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [100.0 + index for index in range(len(dates))],
                "series_id": "DEXJPUS",
                "source_id": "FRED_GRAPH_CSV_PUBLIC",
                "source_path_or_url": "fixture://dexjpus-current-history",
                "vintage": "public_final_daily",
            }
        )
        certification = pd.DataFrame(
            [{"pool": "P3", "sensor_id": "P3.7", "sensor_weight": 1.0, "sensor": "JPYUSD"}]
        )

        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=dates,
                fred_l1=pd.DataFrame(),
                round2_observations=round2,
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={"sensor:P3.7": "dexjpus-hash"},
                source_evidence_verified=True,
            )
            manifest = json.loads(files["source_manifest"].read_text(encoding="utf-8"))
            lineage = next(
                row for row in manifest["materialized_sensor_lineage"] if row["sensor_id"] == "P3.7"
            )

            self.assertIn("current-history", lineage["revision_vintage_notes"])
            self.assertNotIn("Decision-time certified", lineage["revision_vintage_notes"])

    def test_round2_observations_can_make_core_pool_operational(self):
        dates = pd.bdate_range("2018-01-02", periods=320).strftime("%Y-%m-%d").tolist()
        round2 = pd.concat(
            [
                pd.DataFrame(
                    {
                        "sensor_id": sensor_id,
                        "observation_date": dates,
                        "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                        "raw_value": [100.0 + index + offset for index in range(len(dates))],
                        "series_id": series_id,
                        "source_id": "OFFICIAL_FIXTURE",
                        "source_path_or_url": f"fixture://{series_id}",
                        "vintage": "public_final_daily",
                    }
                )
                for offset, (sensor_id, series_id) in enumerate(
                    [("P3.2", "VIX"), ("P3.4", "SOX"), ("P3.5", "COMP"), ("P3.6", "USDTWD")]
                )
            ],
            ignore_index=True,
        )
        certification = pd.DataFrame(
            [
                {"pool": "P3", "sensor_id": "P3.2", "sensor_weight": 2.0, "sensor": "VIX"},
                {"pool": "P3", "sensor_id": "P3.4", "sensor_weight": 3.0, "sensor": "SOX"},
                {"pool": "P3", "sensor_id": "P3.5", "sensor_weight": 1.5, "sensor": "COMP"},
                {"pool": "P3", "sensor_id": "P3.6", "sensor_weight": 2.5, "sensor": "USDTWD"},
            ]
        )

        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=dates,
                fred_l1=pd.DataFrame(),
                round2_observations=round2,
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={
                    "sensor:P3.2": "vix-hash",
                    "sensor:P3.4": "sox-hash",
                    "sensor:P3.5": "comp-hash",
                    "sensor:P3.6": "usdtwd-hash",
                },
                source_evidence_verified=True,
            )
            ledger = pd.read_csv(files["daily_g_ledger"], keep_default_na=False)
            coverage = pd.read_csv(files["date_pool_coverage"])

            self.assertAlmostEqual(0.45, coverage[coverage["pool"] == "P3"]["valid_weight_coverage"].max())
            self.assertTrue((ledger["g_state"] != "NA").any())
            matrix = pd.read_csv(files["sensor_source_certification_matrix"])
            p3_2 = matrix[matrix["sensor_id"] == "P3.2"].iloc[0]
            self.assertEqual("vix-hash", p3_2["input_artifact_sha256"])
            self.assertEqual("OFFICIAL_FIXTURE", p3_2["actual_source_id"])
            manifest = json.loads(files["source_manifest"].read_text(encoding="utf-8"))
            p3_2_lineage = next(
                row for row in manifest["materialized_sensor_lineage"] if row["sensor_id"] == "P3.2"
            )
            self.assertEqual("vix-hash", p3_2_lineage["raw_artifact_sha256"])
            self.assertEqual(64, len(p3_2_lineage["extract_sha256"]))
            self.assertEqual("next Taiwan tradable open after observation", p3_2_lineage["available_at_rule"])
            self.assertTrue(files["sensor_risk_observations"].is_file())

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
