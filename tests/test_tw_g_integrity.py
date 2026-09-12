import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from CODE.tw_g.materialize import materialize_foundation


REPO_ROOT = Path(__file__).resolve().parents[1]
INTEGRITY_MANIFEST = REPO_ROOT / "MODEL" / "TW_G" / "TW_G3_SENSOR_INTEGRITY_MANIFEST.csv"


class TWG3IntegrityTests(unittest.TestCase):
    def test_canonical_integrity_manifest_covers_all_original_slots_with_independent_statuses(self):
        self.assertTrue(INTEGRITY_MANIFEST.exists())
        manifest = pd.read_csv(INTEGRITY_MANIFEST, keep_default_na=False)

        self.assertEqual(69, len(manifest))
        self.assertEqual(69, manifest["sensor_id"].nunique())
        self.assertTrue(
            {
                "pool",
                "sensor_id",
                "original_semantics",
                "original_weight",
                "current_series_id",
                "lineage_kind",
                "semantic_integrity",
                "source_pit_integrity",
                "valid_from",
                "valid_to",
                "repair_action",
                "evidence_source_pointer",
            }.issubset(manifest.columns)
        )
        self.assertTrue(manifest["semantic_integrity"].ne("").all())
        self.assertTrue(manifest["source_pit_integrity"].ne("").all())
        p7_6 = manifest.loc[manifest["sensor_id"].eq("P7.6")].iloc[0]
        self.assertEqual("P7.6", p7_6["current_series_id"])
        self.assertEqual("ORIGINAL", p7_6["lineage_kind"])

    def test_semantic_break_series_are_excluded_while_allowed_proxy_remains_traceable(self):
        certification = pd.DataFrame(
            [
                {"pool": "P2", "sensor_id": "P2.3", "sensor_weight": 2.0, "sensor": "funding"},
                {"pool": "P3", "sensor_id": "P3.9", "sensor_weight": 2.0, "sensor": "futures"},
                {"pool": "P5", "sensor_id": "P5.4", "sensor_weight": 1.0, "sensor": "guidance"},
            ]
        )
        risks = pd.DataFrame(
            [
                {
                    "sensor_id": sensor_id,
                    "observation_date": "2020-01-02",
                    "available_at": "2020-01-03T01:00:00+00:00",
                    "raw_value": 50.0,
                    "value": 50.0,
                    "series_id": series_id,
                    "source_id": "fixture",
                    "source_path_or_url": "fixture://integrity",
                    "vintage": "fixture",
                    "formula_id": "fixture",
                }
                for sensor_id, series_id in [
                    ("P2.3", "OFR_FSI_FUNDING"),
                    ("P3.9", "TXO_PUT_CALL_OPEN_INTEREST_RATIO"),
                    ("P5.4", "PMI_ORDERS_OUTLOOK_STRESS"),
                ]
            ]
        )
        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=["2020-01-03"],
                fred_l1=pd.DataFrame(),
                additional_risks=risks,
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={"final_g_contract_handoff": "fixture"},
                source_evidence_verified=True,
            )
            matrix = pd.read_csv(files["sensor_source_certification_matrix"], keep_default_na=False).set_index("sensor_id")
            risk_rows = pd.read_csv(files["sensor_risk_observations"], keep_default_na=False)

        self.assertEqual("PROXY_ALLOWED", matrix.loc["P2.3", "lineage_kind"])
        self.assertEqual("PIT_CERTIFIED_MATERIALIZED", matrix.loc["P2.3", "actual_status"])
        self.assertEqual("SEMANTIC_FAIL_CLOSED_NA", matrix.loc["P3.9", "actual_status"])
        self.assertEqual("SEMANTIC_FAIL_CLOSED_NA", matrix.loc["P5.4", "actual_status"])
        self.assertIn("gap_classification", matrix.columns)
        self.assertEqual("NONE", matrix.loc["P2.3", "gap_classification"])
        self.assertEqual(
            "ACQUISITION_OR_MATERIALIZATION_GAP",
            matrix.loc["P3.9", "gap_classification"],
        )
        self.assertEqual({"P2.3"}, set(risk_rows["sensor_id"]))

    def test_p7_6_keeps_its_frozen_slot_with_a_limitation_not_a_replacement_lineage(self):
        certification = pd.DataFrame(
            [{"pool": "P7", "sensor_id": "P7.6", "sensor_weight": 1.0, "sensor": "options"}]
        )
        with TemporaryDirectory() as output_directory:
            files = materialize_foundation(
                decision_dates=["2020-01-03"],
                fred_l1=pd.DataFrame(),
                certification=certification,
                output_dir=Path(output_directory),
                source_hashes={"final_g_contract_handoff": "fixture"},
                source_evidence_verified=True,
            )
            matrix = pd.read_csv(files["sensor_source_certification_matrix"], keep_default_na=False)

        self.assertEqual("ORIGINAL", matrix.iloc[0]["lineage_kind"])
        self.assertEqual("P7.6", matrix.iloc[0]["lineage_id"])
        self.assertEqual("EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION", matrix.iloc[0]["actual_status"])
