import unittest
import json
import tempfile
from pathlib import Path

import pandas as pd

from CODE.research import run_job45_integrated_reopen as integrated
from CODE.research import run_job45_integrated_cost_v3 as cost_v3


class IntegratedReopenTests(unittest.TestCase):
    def test_cost_sensitivity_uses_the_exact_completed_v3_engine(self):
        self.assertEqual("CODE.research.run_job45_integrated_portfolio_engine_v3",
                         cost_v3.replay_year_target_weight.__module__)
        for name in ("BRIDGE_K1_V3_MAIN", "NO_REPEAT_K1_MAIN", "BRIDGE_SOFT_V3_MAIN",
                     "BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY"):
            self.assertIn(name, cost_v3.candidate_catalog())

    def test_pre_replay_fingerprint_can_be_superseded_without_losing_prior_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "candidate_input_fingerprint.json"
            path.write_text('{"engine":"old"}\n', encoding="utf-8")
            integrated.write_replay_fingerprint(path, {"engine": "new"})
            self.assertEqual({"engine": "new"}, json.loads(path.read_text(encoding="utf-8")))
            history = json.loads((root / "pre_replay_fingerprint_history.json").read_text(encoding="utf-8"))
            self.assertEqual({"engine": "old"}, history[0]["prior_fingerprint"])

    def test_matched_catalog_separates_score_pool_and_soft_k_axes(self):
        cells = integrated.candidate_catalog()
        bridge = cells["BRIDGE_K1_MAIN"]
        dedup = cells["DEDUP_K1_MAIN"]
        soft = cells["BRIDGE_SOFT_MAIN"]
        strict = cells["BRIDGE_SOFT_STRICT_ACT"]
        forced = cells["BRIDGE_SOFT_FORCED_ACT"]
        self.assertEqual(bridge["pool_mode"], dedup["pool_mode"])
        self.assertEqual(bridge["dynamic_soft_slots"], dedup["dynamic_soft_slots"])
        self.assertNotEqual(bridge["score_mode"], dedup["score_mode"])
        self.assertEqual(soft["score_mode"], strict["score_mode"])
        self.assertEqual(soft["dynamic_soft_slots"], strict["dynamic_soft_slots"])
        self.assertEqual("NONE", soft["pool_mode"])
        self.assertEqual("STRICT_NO_MAIN", strict["pool_mode"])
        self.assertEqual("FORCED", forced["pool_mode"])

    def test_contingency_repair_keeps_three_pool_cells_matched(self):
        cells = integrated.candidate_catalog()
        names = ("BRIDGE_SOFT_SAFE_MAIN", "BRIDGE_SOFT_SAFE_STRICT_ACT", "BRIDGE_SOFT_SAFE_FORCED_ACT")
        for name in names:
            self.assertTrue(cells[name]["contingency_action_reserve"])
            self.assertTrue(cells[name]["dynamic_soft_slots"])
        self.assertEqual(["NONE", "STRICT_NO_MAIN", "FORCED"],
                         [cells[name]["pool_mode"] for name in names])

    def test_w6_ablations_change_one_axis_from_safe_soft_baseline(self):
        cells = integrated.candidate_catalog()
        baseline = cells["BRIDGE_SOFT_SAFE_MAIN"]
        changes = {
            "BRIDGE_SOFT_SAFE_NO_REPLACEMENT": {"replacement_enabled": False},
            "BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY": {"score_mode": "NO_REPEAT"},
            "BRIDGE_SOFT_SAFE_NO_EARLY_EXIT": {"early_exit_score_drop_ratio": None},
            "BRIDGE_SOFT_SAFE_NO_WEAK_ENTRY": {"run1_weak_entry_first": False},
            "BRIDGE_SOFT_SAFE_G_NONE": {"g_interaction_profile": "NONE"},
        }
        for name, delta in changes.items():
            expected = {**baseline, **delta}
            self.assertEqual(expected, cells[name], name)

    def test_staged_g_cell_keeps_soft_dynamic_k_without_fixed_ten_holdings_ceiling(self):
        cells = integrated.candidate_catalog()
        baseline = cells["BRIDGE_SOFT_SAFE_MAIN"]
        self.assertEqual({**baseline, "staged_g_contingency": True},
                         cells["BRIDGE_SOFT_STAGED_MAIN"])
        self.assertEqual({**baseline, "staged_g_contingency": True,
                          "staged_g_contract": True},
                         cells["BRIDGE_SOFT_STAGED_CONTRACT_MAIN"])
        self.assertEqual(cells["BRIDGE_SOFT_STAGED_CONTRACT_MAIN"],
                         cells["BRIDGE_SOFT_STAGED_CONTRACT_DIAGNOSTIC"])

    def test_repeat_priority_interaction_has_fixed_k_and_soft_k_controls(self):
        cells = integrated.candidate_catalog()
        self.assertEqual({**cells["BRIDGE_K1_MAIN"], "score_mode": "NO_REPEAT"},
                         cells["NO_REPEAT_K1_MAIN"])
        self.assertEqual({**cells["BRIDGE_SOFT_SAFE_MAIN"], "score_mode": "NO_REPEAT"},
                         cells["BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY"])
        self.assertEqual({**cells["BRIDGE_SOFT_SAFE_MAIN"],
                          "repeat_add_priority_enabled": False},
                         cells["BRIDGE_SOFT_SAFE_NO_REPEAT_ORDER_PRIORITY"])
        self.assertEqual({**cells["BRIDGE_SOFT_SAFE_MAIN"],
                          "score_mode": "NO_REPEAT", "repeat_add_priority_enabled": False},
                         cells["BRIDGE_SOFT_SAFE_NO_REPEAT_FULL"])

    def test_pure_exit_ablation_retains_deterioration_threshold(self):
        cells = integrated.candidate_catalog()
        baseline = cells["BRIDGE_SOFT_SAFE_MAIN"]
        pure = cells["BRIDGE_SOFT_SAFE_NO_EARLY_EXIT_EXECUTION"]
        self.assertEqual({**baseline, "stock_early_exit_enabled": False}, pure)
        self.assertEqual(baseline["early_exit_score_drop_ratio"],
                         pure["early_exit_score_drop_ratio"])

    def test_dual_pool_rows_keep_main_and_lower_confidence_identities_disjoint(self):
        main = pd.DataFrame({"m_score": [2.0]}, index=[10])
        broad = pd.DataFrame({"m_score": [1.0, 2.0]}, index=[11, 10])
        rows = integrated.assemble_rows(main, broad, include_activation=True)
        self.assertEqual([10, 11], rows.index.tolist())
        self.assertEqual(["MAIN", "ACTIVATION"], rows.candidate_pool.tolist())

    def test_main_only_rows_do_not_carry_activation_identity(self):
        main = pd.DataFrame({"m_score": [2.0]}, index=[10])
        broad = pd.DataFrame({"m_score": [1.0, 2.0]}, index=[11, 10])
        rows = integrated.assemble_rows(main, broad, include_activation=False)
        self.assertEqual([10], rows.index.tolist())
        self.assertEqual(["MAIN"], rows.candidate_pool.tolist())
