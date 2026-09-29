"""Risk checks for the bounded W2 conditional-slot contraction repair."""
import unittest

import pandas as pd

from CODE.research.job45_g_dsm_interaction import resolve_daily_policy
from CODE.research.run_job4_target_weight_portfolio import dynamic_slot_transition


class ConditionalContractionTests(unittest.TestCase):
    def test_expired_condition_removes_weakest_normal_but_not_strong(self):
        scores = pd.DataFrame({"code": ["winner", "weak"], "score": [10.0, 2.0]})
        selected, transitions = dynamic_slot_transition(
            scores, current_codes={"winner", "weak"},
            holding_states={"winner": "STRONG", "weak": "NORMAL"},
            desired_slots=1, replacement_margin=0.25,
            contract_excess_slots=True,
        )
        self.assertEqual(selected.code.tolist(), ["winner"])
        self.assertEqual(transitions["weak"], "EXIT_G_CONDITIONED_SLOT_CONTRACTION")
        self.assertEqual(transitions["winner"], "HOLD_STRONG_PERSISTENCE")

    def test_all_strong_names_are_protected_from_discretionary_contraction(self):
        scores = pd.DataFrame({"code": ["a", "b"], "score": [10.0, 2.0]})
        selected, transitions = dynamic_slot_transition(
            scores, current_codes={"a", "b"},
            holding_states={"a": "STRONG", "b": "STRONG"},
            desired_slots=1, replacement_margin=0.25,
            contract_excess_slots=True,
        )
        self.assertEqual(set(selected.code), {"a", "b"})
        self.assertNotIn("EXIT_G_CONDITIONED_SLOT_CONTRACTION", transitions.values())

    def test_recent_downgrade_window_needs_stock_proof_and_never_expands_g(self):
        common = dict(profile="K_RECENTDOWN5_WEAK2_CONTRACT", cap=0.8, prior_cap=0.8,
                      strong_breadth=0, base_slots=1, base_quantile=0.9,
                      base_score_drop_ratio=0.1, base_replacement_margin=0.25)
        active = resolve_daily_policy(**common, weak_stock_evidence=True,
                                      recent_g_downgrade=True)
        self.assertEqual(active.slots, 2)
        self.assertTrue(active.contract_excess_slots)
        self.assertLessEqual(active.cap_utilization * common["cap"], common["cap"])
        self.assertEqual(resolve_daily_policy(**common, weak_stock_evidence=False,
                                              recent_g_downgrade=True).slots, 1)
        self.assertEqual(resolve_daily_policy(**common, weak_stock_evidence=True,
                                              recent_g_downgrade=False).slots, 1)


if __name__ == "__main__":
    unittest.main()
