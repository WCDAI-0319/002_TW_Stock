import unittest


class Job2A5MopsForwardCaptureTests(unittest.TestCase):
    def test_source_urls_cover_each_required_market_and_reporting_class(self):
        from CODE.research.capture_job2a5_mops_p5_1_forward import source_specs

        specs = source_specs(115, 8)

        self.assertEqual(4, len(specs))
        self.assertEqual(
            {("sii", "0"), ("sii", "1"), ("otc", "0"), ("otc", "1")},
            {(spec["market"], spec["company_class"]) for spec in specs},
        )
        self.assertTrue(all("t21sc03_115_8_" in spec["url"] for spec in specs))


if __name__ == "__main__":
    unittest.main()
