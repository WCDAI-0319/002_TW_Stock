import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class WorkflowSkillIntegrationV2Tests(unittest.TestCase):
    def _skill(self, name: str) -> str:
        return (ROOT / "SKILLS" / name / "SKILL.md").read_text(encoding="utf-8")

    def test_candidate_validation_is_autonomous_but_freeze_requires_user_approval(self):
        text = self._skill("validation")
        self.assertIn("authorized active Job Contract", text)
        self.assertNotIn("user-approved Candidate", text)
        self.assertIn("explicit user approval", text)

    def test_performance_evaluates_fixed_candidate_without_tuning_or_promotion(self):
        text = self._skill("performance")
        self.assertIn("fixed Candidate/package", text)
        self.assertNotIn("frozen Run Two candidate", text)
        self.assertIn("does not tune", text)
        self.assertIn("does not itself Freeze", text)

    def test_optimize_allows_job2_recursive_iteration_without_crossing_job1_boundary(self):
        text = self._skill("optimize")
        self.assertIn("recursively", text)
        self.assertIn("Job1 Select/Entry/Profit/Exit remain frozen", text)

    def test_profit_sum_makes_job2_yearly_reset_primary(self):
        text = self._skill("profit_sum")
        self.assertIn("YEARLY_RESET", text)
        self.assertIn("2017-2025", text)
        self.assertIn("NT$1,000,000", text)

    def test_router_has_no_duplicate_domain_classes_or_auto_planning_methods(self):
        policy = json.loads((ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json").read_text(encoding="utf-8"))
        self.assertFalse({"model_bug", "model_optimization", "candidate_validation", "portfolio_evaluation"} & set(policy["task_classes"]))
        for task_class in ("architecture_decision", "large_feature"):
            self.assertFalse({"global:grill-with-docs", "global:to-spec", "global:to-tickets"} & set(policy["task_classes"][task_class]))
        self.assertFalse(any(path.name in {"model_bug", "model_optimization", "candidate_validation", "portfolio_evaluation"} for path in (ROOT / "SKILLS").iterdir()))


if __name__ == "__main__":
    unittest.main()
