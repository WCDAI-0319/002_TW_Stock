import unittest

import pandas as pd


class Job2FullCompositionTests(unittest.TestCase):
    def test_candidate_preserves_each_pool_observed_weight_mass_and_allows_no_unobserved_sensor(self):
        from CODE.research.optimize_job2_g_full_composition import validate_composition_candidate

        certification = pd.DataFrame(
            [
                {"pool": "P1", "sensor_id": "P1.a", "sensor_weight": 2.0},
                {"pool": "P1", "sensor_id": "P1.missing", "sensor_weight": 1.0},
                *[
                    {"pool": pool, "sensor_id": f"{pool}.a", "sensor_weight": 1.0}
                    for pool in ("P2", "P3", "P4", "P5", "P6", "P7")
                ],
            ]
        )
        observed = {"P1.a", "P2.a", "P3.a", "P4.a", "P5.a", "P6.a", "P7.a"}
        budgets = {"P1": 25, "P2": 15, "P3": 20, "P4": 12, "P5": 12, "P6": 8, "P7": 8}

        actual = validate_composition_candidate(
            pool_budgets=budgets,
            sensor_weights={sensor: 1.0 if sensor != "P1.a" else 2.0 for sensor in observed},
            certification=certification,
            observed_sensor_ids=observed,
        )

        self.assertEqual(2.0, actual["P1.a"])
        with self.assertRaises(ValueError):
            validate_composition_candidate(
                pool_budgets=budgets,
                sensor_weights={**actual, "P1.missing": 1.0},
                certification=certification,
                observed_sensor_ids=observed,
            )

    def test_candidate_rejects_an_observed_pool_weight_mass_change(self):
        from CODE.research.optimize_job2_g_full_composition import validate_composition_candidate

        certification = pd.DataFrame(
            [
                *[
                    {"pool": pool, "sensor_id": f"{pool}.a", "sensor_weight": 1.0}
                    for pool in ("P1", "P2", "P3", "P4", "P5", "P6", "P7")
                ],
            ]
        )
        observed = set(certification["sensor_id"])
        budgets = {"P1": 25, "P2": 15, "P3": 20, "P4": 12, "P5": 12, "P6": 8, "P7": 8}

        with self.assertRaises(ValueError):
            validate_composition_candidate(
                pool_budgets=budgets,
                sensor_weights={sensor: 2.0 for sensor in observed},
                certification=certification,
                observed_sensor_ids=observed,
            )

    def test_candidate_generation_is_seeded_and_keeps_every_pool_positive(self):
        from CODE.research.optimize_job2_g_full_composition import generate_composition_candidates

        certification = pd.DataFrame(
            [
                *[
                    {"pool": pool, "sensor_id": f"{pool}.a", "sensor_weight": 1.0}
                    for pool in ("P1", "P2", "P3", "P4", "P5", "P6", "P7")
                ],
            ]
        )
        baseline = {"P1": 25, "P2": 15, "P3": 20, "P4": 12, "P5": 12, "P6": 8, "P7": 8}

        first = generate_composition_candidates(certification, set(certification["sensor_id"]), baseline, count=3, seed=7)
        second = generate_composition_candidates(certification, set(certification["sensor_id"]), baseline, count=3, seed=7)

        self.assertEqual(first, second)
        self.assertEqual(3, len(first))
        self.assertTrue(all(value > 0.0 for candidate in first for value in candidate["pool_budgets"].values()))

    def test_robust_selector_prefers_candidate_that_improves_every_primary_dimension(self):
        from CODE.research.optimize_job2_g_full_composition import select_robust_candidate

        candidates = pd.DataFrame(
            [
                {"candidate_id": "weak", "cap_equivalent_profit_sum": 10.0, "median_year_profit_sum": 1.0, "worst_year_profit_sum": -5.0, "negative_return_avoided": 2.0, "positive_return_retained": 0.8},
                {"candidate_id": "robust", "cap_equivalent_profit_sum": 11.0, "median_year_profit_sum": 2.0, "worst_year_profit_sum": -4.0, "negative_return_avoided": 3.0, "positive_return_retained": 0.9},
            ]
        )

        selected = select_robust_candidate(candidates)

        self.assertEqual("robust", selected["candidate_id"])

    def test_candidate_certification_changes_only_explicitly_eligible_sensor_weights(self):
        from CODE.research.optimize_job2_g_full_composition import candidate_certification

        certification = pd.DataFrame(
            [
                {"pool": "P1", "sensor_id": "P1.observed", "sensor_weight": 2.0},
                {"pool": "P1", "sensor_id": "P1.unavailable", "sensor_weight": 7.0},
            ]
        )

        actual = candidate_certification(certification, {"P1.observed": 2.0})

        self.assertEqual(2.0, actual.loc[actual.sensor_id.eq("P1.observed"), "sensor_weight"].iloc[0])
        self.assertEqual(7.0, actual.loc[actual.sensor_id.eq("P1.unavailable"), "sensor_weight"].iloc[0])

    def test_rejects_any_2026_or_later_date(self):
        from CODE.research.optimize_job2_g_full_composition import assert_pre_2026_only

        assert_pre_2026_only(["2017-01-03", "2025-12-31"])
        with self.assertRaises(ValueError):
            assert_pre_2026_only(["2026-01-01"])


if __name__ == "__main__":
    unittest.main()
