import unittest

from CODE.monster50.source_provenance import validate_source_manifest


class Monster50SourceProvenanceTests(unittest.TestCase):
    def test_blocks_manifest_missing_required_provenance(self):
        result = validate_source_manifest({"source_url": "https://example.test"})

        self.assertEqual("BLOCKED", result["status"])
        self.assertIn("source_sha256", result["missing_fields"])
        self.assertIn("available_at_rule", result["missing_fields"])

    def test_certifies_only_complete_declared_pit_manifest(self):
        result = validate_source_manifest(
            {
                "source_url": "https://example.test/market.csv",
                "source_sha256": "a" * 64,
                "retrieved_at": "2026-09-09T10:30:00+08:00",
                "period_start": "2017-01-01",
                "period_end": "2025-12-31",
                "available_at_rule": "close_t_available_next_open",
                "price_convention": "official_raw_prices_with_event_ledger",
                "pit_status": "PIT_CERTIFIED",
            }
        )

        self.assertEqual("PIT_CERTIFIED", result["status"])
        self.assertEqual([], result["missing_fields"])


if __name__ == "__main__":
    unittest.main()
