import unittest

from CODE.monster50.legacy_ohlcv_proxy import assess_anchor_reconciliation


class LegacyOhlcvProxyTests(unittest.TestCase):
    def test_accepts_exact_official_anchor_as_research_proxy_only(self):
        result = assess_anchor_reconciliation(
            {"0050": ("1", "2", "1", "2", "10"), "2330": ("3", "4", "3", "4", "20")},
            {"0050": ("1", "2", "1", "2", "10"), "2330": ("3", "4", "3", "4", "20")},
        )
        self.assertEqual("PIT_PROXY_RESEARCH_ONLY", result["status"])
        self.assertEqual(2, result["exact_match_count"])

    def test_fails_when_common_rows_do_not_match(self):
        result = assess_anchor_reconciliation(
            {"0050": ("1", "2", "1", "2", "10")},
            {"0050": ("1", "2", "1", "2.1", "10")},
        )
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual(1, result["mismatch_count"])


if __name__ == "__main__":
    unittest.main()
