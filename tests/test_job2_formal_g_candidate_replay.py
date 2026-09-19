import unittest


class Job2FormalGCandidateReplayTests(unittest.TestCase):
    def test_authorized_replacements_map_to_conceptual_slots_and_budgets(self):
        from CODE.research.replay_job2_formal_g_candidate import prepare_candidate_rows

        risks, weights = prepare_candidate_rows(
            [{"sensor_id": "P5R.1", "risk": "60", "decision_date": "2020-01-02"}],
            [{"sensor_id": "P7R.1", "risk": "80", "decision_date": "2020-01-02"}],
        )

        self.assertEqual("P5.1", risks[0]["sensor_id"])
        self.assertEqual("P7.5", risks[1]["sensor_id"])
        self.assertEqual(4.8, weights["P5.1"])
        self.assertEqual(3.2, weights["P7.5"])

    def test_authorized_replacement_weights_may_only_stay_within_their_pool_budget(self):
        from CODE.research.replay_job2_formal_g_candidate import prepare_candidate_rows

        _, weights = prepare_candidate_rows(
            [{"sensor_id": "P5R.1", "risk": "60", "decision_date": "2020-01-02"}],
            [{"sensor_id": "P7R.1", "risk": "80", "decision_date": "2020-01-02"}],
            p5_weight=12.0,
            p7_weight=8.0,
        )

        self.assertEqual(12.0, weights["P5.1"])
        self.assertEqual(8.0, weights["P7.5"])
        with self.assertRaises(ValueError):
            prepare_candidate_rows([], [], p5_weight=12.1, p7_weight=8.0)


if __name__ == "__main__":
    unittest.main()
