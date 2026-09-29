import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.job4_baseline_v2_salvage import (
    LEGACY_LEDGER_CLASSES, LEGACY_REJECTED_QUESTION_IDS, REJECTED_PATH_CLASSES,
)
from CODE.research.run_job4_baseline_v2_yellow75 import ROOT, PRIOR, geometric


class BaselineV2InteractionTests(unittest.TestCase):
    def test_geometric_uses_fixed_invested_year_vector(self):
        self.assertAlmostEqual(0.10, geometric([.10] * 8), places=12)
        alternating = [.50, -.20] * 4
        self.assertLess(geometric(alternating), np.mean(alternating))
        with self.assertRaisesRegex(ValueError, "INVALID_FIXED"):
            geometric([.10] * 7)
        with self.assertRaisesRegex(ValueError, "INVALID_FIXED"):
            geometric([.10] * 7 + [-1])

    def test_old_rejected_claims_and_ledger_have_explicit_taxonomy(self):
        registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text())
        rejected = {p for question in registry["questions"]
                    if question["question_id"] in LEGACY_REJECTED_QUESTION_IDS
                    for p in question["rejected_repairs"]}
        self.assertEqual(rejected, set(REJECTED_PATH_CLASSES))
        ledger = pd.read_csv("DATA/derived/job4_20260925/rejection_ledger.csv")
        self.assertEqual(set(ledger.candidate_id), set(LEGACY_LEDGER_CLASSES))

    def test_exact_yearly_reset_four_cell_identity_and_noop(self):
        annual = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_annual.csv")
        self.assertEqual(list(range(2018, 2026)), annual.year.tolist())
        np.testing.assert_allclose(annual.g_effect_baseline_v2 - annual.g_effect_fmb,
                                   annual.pair_interaction, atol=1e-12)
        np.testing.assert_allclose(annual.strategy_effect_yellow75 - annual.strategy_effect_current,
                                   annual.pair_interaction, atol=1e-12)
        previous = pd.read_csv(PRIOR / "replays/G_CLOSURE__CURRENT_REBUILT/yearly_metrics.csv")
        np.testing.assert_allclose(annual.A_yearly_return,
                                   previous[previous.year.between(2018, 2025)].yearly_return,
                                   atol=1e-12)

    def test_selected_cell_and_cap_guards_are_evidence_bound(self):
        summary = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv").set_index("cell")
        self.assertEqual(set("ABCD"), set(summary.index))
        inherited = pd.read_csv(PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv")
        expected = geometric(inherited[inherited.year.between(2018, 2025)].yearly_return)
        self.assertAlmostEqual(expected, summary.loc["C", "geometric_mean_return"], places=12)
        self.assertTrue(summary.all_cap_invariants_pass.astype(str).eq("True").all())
        for key in "ABD":
            path = ROOT / "replays" / summary.loc[key, "candidate_id"] / "yearly_metrics.csv"
            self.assertTrue(path.is_file())
        self.assertEqual("PASS", json.loads((ROOT / "inherited_cell_verification.json").read_text())["status"])

    def test_salvage_cube_is_complete_and_mobius_effects_reconcile(self):
        design = json.loads((ROOT / "salvage_composite_design.json").read_text())
        self.assertEqual(["RET20_GREEN", "MIDDLE130"], design["survivors"])
        cells = pd.read_csv(ROOT / "salvage_composite_cell_summary.csv", dtype={"mask": str})
        effects = pd.read_csv(ROOT / "salvage_composite_ablation.csv", dtype={"mask": str})
        self.assertEqual(set(f"{i:03b}" for i in range(8)), set(cells["mask"]))
        self.assertEqual(56, len(effects))
        self.assertEqual(list(range(2018, 2026)), sorted(effects.year.unique()))
        for _, year in effects.groupby("year"):
            self.assertAlmostEqual(year.effect.sum(), year.full_stack_increment.iloc[0], places=11)
        interaction = pd.read_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv").set_index("cell")
        self.assertAlmostEqual(cells.set_index("mask").loc["000", "geometric_return"],
                               interaction.loc["C", "geometric_mean_return"], places=12)
        self.assertAlmostEqual(cells.set_index("mask").loc["001", "geometric_return"],
                               interaction.loc["D", "geometric_mean_return"], places=12)


if __name__ == "__main__":
    unittest.main()
