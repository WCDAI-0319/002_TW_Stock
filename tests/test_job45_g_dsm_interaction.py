import unittest

from CODE.research.job45_g_dsm_interaction import PROFILES, resolve_daily_policy


def policy(profile, *, cap=0.8, prior=1.0, weak=True, breadth=8):
    return resolve_daily_policy(
        profile, cap=cap, prior_cap=prior, weak_stock_evidence=weak,
        strong_breadth=breadth, base_slots=1, base_quantile=0.90,
        base_score_drop_ratio=0.10, base_replacement_margin=0.25,
    )


class GDSMInteractionTests(unittest.TestCase):
    def test_default_is_exact_identity_even_with_g_downgrade(self):
        p = policy("NONE")
        self.assertEqual((p.slots, p.cap_utilization, p.admission_quantile,
                          p.score_drop_ratio, p.replacement_margin, p.protect_strong),
                         (1, 1.0, 0.90, 0.10, 0.25, True))

    def test_conditional_slots_are_year_agnostic_and_do_not_cap_holdings(self):
        self.assertEqual(policy("K_ORANGE2", cap=0.5, prior=0.5, weak=False).slots, 2)
        self.assertEqual(policy("K_ORANGE2", cap=0.8).slots, 1)
        self.assertEqual(policy("K_DOWN_WEAK2").slots, 2)
        self.assertEqual(policy("K_DOWN_WEAK2", weak=False).slots, 1)
        self.assertEqual(policy("K_DOWN_WEAK2", cap=0.8, prior=0.8).slots, 1)
        self.assertEqual(policy("K_FASTDOWN_WEAK2", cap=0.8).slots, 1)
        self.assertEqual(policy("K_FASTDOWN_WEAK2", cap=0.5).slots, 2)

    def test_all_interactions_preserve_inherited_g_outer_bound(self):
        for name in PROFILES:
            for cap in (0.0, 0.5, 0.8, 1.0):
                p = policy(name, cap=cap)
                self.assertGreaterEqual(p.cap_utilization, 0)
                self.assertLessEqual(p.cap_utilization, 1)
                self.assertLessEqual(cap * p.cap_utilization, cap)

    def test_hold_proof_requires_downgrade_and_stock_loss_in_engine(self):
        self.assertEqual(policy("HOLD_DOWN05").score_drop_ratio, 0.05)
        self.assertEqual(policy("HOLD_DOWN05", cap=0.8, prior=0.8).score_drop_ratio, 0.10)
        self.assertEqual(policy("INTEGRATED_K2_HOLD05").slots, 2)
        self.assertEqual(policy("INTEGRATED_K2_HOLD05").score_drop_ratio, 0.05)
        self.assertEqual(policy("INTEGRATED_K2_HOLD05", weak=False).slots, 1)

    def test_unpromotable_diagnostics_are_isolated(self):
        self.assertEqual(policy("ENTRY_DOWN_Q95").admission_quantile, 0.95)
        self.assertEqual(policy("REPLACE_DOWN_MARGIN10").replacement_margin, 0.10)
        self.assertFalse(policy("WINNER_DOWN_UNPROTECT").protect_strong)
        self.assertEqual(policy("BREADTH_GREEN_K3", cap=1.0, prior=1.0).slots, 3)
        self.assertEqual(policy("BREADTH_GREEN_K3", cap=0.8).slots, 1)
        with self.assertRaises(ValueError):
            policy("UNKNOWN")


if __name__ == "__main__":
    unittest.main()
