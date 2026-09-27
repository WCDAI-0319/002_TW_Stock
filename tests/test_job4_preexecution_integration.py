from __future__ import annotations

import unittest

import pandas as pd

from CODE.research.run_job4_preexecution_integration import (
    build_benchmark_bridge,
    build_semantic_matrix,
    extract_finra_2017_2025,
    shapley_three_stage,
)


def _cube() -> pd.DataFrame:
    values = {
        "BASE": 10.0,
        "FRONT_ONLY": 12.0,
        "MIDDLE_ONLY": 13.0,
        "BACK_ONLY": 14.0,
        "FRONT_MIDDLE": 17.0,
        "FRONT_BACK": 19.0,
        "MIDDLE_BACK": 21.0,
        "FRONT_MIDDLE_BACK": 30.0,
    }
    return pd.DataFrame(
        {"candidate_id": key, "year": 2019, "yearly_return": value / 100.0}
        for key, value in values.items()
    )


class Job4PreexecutionIntegrationTests(unittest.TestCase):
    def test_three_stage_shapley_exactly_reconciles_full_cube(self) -> None:
        result = shapley_three_stage(_cube(), metric="yearly_return")
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result.contribution_pp.sum(), 20.0, places=12)

    def test_benchmark_bridge_is_exact_and_non_double_counted(self) -> None:
        current_base = pd.DataFrame(
            [{"year": 2019, "yearly_return": 0.10, "formal_0050_return": 0.36}]
        )
        no_g_base = pd.DataFrame([{"year": 2019, "yearly_return": 0.15}])
        fmb = pd.DataFrame([{"year": 2019, "yearly_return": 0.20}])
        shapley = pd.DataFrame(
            [
                {"year": 2019, "module": "FRONT", "contribution_pp": 2.0},
                {"year": 2019, "module": "MIDDLE", "contribution_pp": 3.0},
                {"year": 2019, "module": "BACK", "contribution_pp": 5.0},
            ]
        )
        result = build_benchmark_bridge(current_base, no_g_base, fmb, shapley, [2019])
        row = result.iloc[0]
        self.assertAlmostEqual(row.total_benchmark_gap_pp, 16.0, places=12)
        parts = (
            row.universe_selector_target_unresolved_pp
            + row.outer_g_participation_pp
            + row.front_routing_pp
            + row.middle_concentration_pp
            + row.back_lifecycle_pp
        )
        self.assertAlmostEqual(parts, row.total_benchmark_gap_pp, places=12)
        self.assertLess(row.internal_bridge_reconciliation_abs_pp, 1e-12)

    def test_semantic_matrix_separates_architecture_from_operational_coverage(self) -> None:
        sensors = pd.DataFrame(
            [
                {
                    "sensor_id": "P1.7",
                    "current_series_id": "P1.7",
                    "semantic_integrity": "ORIGINAL_OK",
                    "source_pit_integrity": "PENDING",
                    "valid_from": pd.NA,
                    "valid_to": pd.NA,
                },
                {
                    "sensor_id": "P2.3",
                    "current_series_id": "OFR_FSI_FUNDING",
                    "semantic_integrity": "PROXY_ALLOWED",
                    "source_pit_integrity": "COMPLETE",
                    "valid_from": "2017-01-03",
                    "valid_to": "2025-12-31",
                },
            ]
        )
        matrix = build_semantic_matrix(sensors)
        breadth = matrix.loc[matrix.concept_signal.eq("50DMA breadth")].iloc[0]
        funding = matrix.loc[matrix.concept_signal.eq("funding stress")].iloc[0]
        rotation = matrix.loc[
            matrix.concept_signal.eq("defensive vs offensive sector rotation")
        ].iloc[0]
        self.assertTrue(bool(breadth.architecturally_present_data_inactive))
        self.assertFalse(bool(breadth.current_g_fully_covers_concept))
        self.assertTrue(bool(funding.current_g_fully_covers_concept))
        self.assertTrue(bool(rotation.genuine_gap_requiring_new_candidate_sidecar))

    def test_finra_extraction_seals_2026_and_assigns_conservative_available_at(self) -> None:
        source = pd.DataFrame(
            {
                "Year-Month": ["2016-12", "2017-01", "2025-12", "2026-01"],
                "Debit": [1, 2, 3, 4],
            }
        )
        result = extract_finra_2017_2025(source)
        self.assertEqual(result.reference_month.tolist(), ["2017-01", "2025-12"])
        self.assertEqual(result.available_at.dt.year.max(), 2026)
        self.assertEqual(
            result.loc[result.reference_month.eq("2017-01"), "available_at"].iloc[0].day,
            21,
        )
        self.assertTrue(result.uses_2026_strategy_outcomes.eq(False).all())


if __name__ == "__main__":
    unittest.main()
