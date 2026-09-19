import unittest


class Job2P5P7RiskMaterializationTests(unittest.TestCase):
    def test_revenue_risk_is_held_after_the_conservative_release_window(self):
        from CODE.research.materialize_job2_p5p7_risks import p5_release_held_risks

        risks = p5_release_held_risks(
            ["2017-02-10", "2017-02-13", "2017-02-14"],
            [{"revenue_month": "2017-01", "positive_yoy_share": "0.40"}],
        )

        self.assertEqual([], [row for row in risks if row["decision_date"] == "2017-02-10"])
        held = [row for row in risks if row["decision_date"] == "2017-02-13"]
        self.assertEqual(1, len(held))
        self.assertEqual("P5R.1", held[0]["sensor_id"])
        self.assertAlmostEqual(60.0, held[0]["risk"])

    def test_margin_level_requires_pit_daily_warmup_before_emitting_risk(self):
        from CODE.research.materialize_job2_p5p7_risks import p7_margin_level_risks

        observations = [
            {"available_at": f"2020-01-{day:03d}", "raw_value": str(day)}
            for day in range(1, 253)
        ]
        risks = p7_margin_level_risks(observations)

        self.assertEqual(1, len(risks))
        self.assertEqual("P7R.1", risks[0]["sensor_id"])
        self.assertAlmostEqual(100.0 * 251.5 / 252.0, risks[0]["risk"])


if __name__ == "__main__":
    unittest.main()
