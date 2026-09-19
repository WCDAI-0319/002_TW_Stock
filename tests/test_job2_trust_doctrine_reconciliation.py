import unittest


class Job2TrustDoctrineReconciliationTests(unittest.TestCase):
    def test_complete_chain_is_certifiable_without_a_distinct_later_period(self):
        from CODE.research.reconcile_job2_trust_doctrine import assess_forward_chain

        verdict = assess_forward_chain(
            source_identity=True,
            deterministic_replay=True,
            immutable_provenance=True,
            conservative_available_at=True,
            schema_and_units=True,
            fail_closed_revision_and_missing=True,
            historical_continuity=True,
            source_specific_stricter_reason=None,
        )

        self.assertEqual("FORWARD_PIT_CERTIFIABLE", verdict.forward_status)
        self.assertEqual("HISTORICAL_VERIFIED_RECONSTRUCTION", verdict.historical_status)
        self.assertEqual("ONE_COMPLETE_CHAIN_SUFFICIENT", verdict.basis)

    def test_explicit_source_specific_gap_remains_fail_closed(self):
        from CODE.research.reconcile_job2_trust_doctrine import assess_forward_chain

        verdict = assess_forward_chain(
            source_identity=True,
            deterministic_replay=True,
            immutable_provenance=True,
            conservative_available_at=True,
            schema_and_units=True,
            fail_closed_revision_and_missing=True,
            historical_continuity=True,
            source_specific_stricter_reason="mutable version behavior has no fail-closed treatment",
        )

        self.assertEqual("FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", verdict.forward_status)
        self.assertEqual("HISTORICAL_FAIL", verdict.historical_status)
        self.assertEqual("SOURCE_SPECIFIC_GAP", verdict.basis)


if __name__ == "__main__":
    unittest.main()
