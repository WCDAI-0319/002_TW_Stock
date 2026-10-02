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

    def test_planner_is_one_post_lock_how_owner_not_a_new_controller(self):
        policy = json.loads((ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf8'))
        contract = policy['workflow_projection']['contract']['execution_planner']
        self.assertEqual('SKILLS/execution-planner/SKILL.md', contract['orchestration_how_owner'])
        self.assertEqual('ROADMAP_JOB', contract['required_scope'])
        self.assertEqual('TERMINAL_PRODUCT_PASS_EXACT_CI_ACK', contract['activation_gate'])
        skill = self._skill('execution-planner')
        self.assertIn('standalone behavior is unchanged', skill)
        self.assertIn('does not schedule a sibling', skill)
        self.assertIn('PLAN_ACCOUNTING', skill)
        self.assertEqual('CENTRAL/WORKSPACE_POLICY.md', policy['skill_responsibility']['when_owner'])

    def test_terminal_and_ci_verify_frozen_plan_without_compiler_entry(self):
        for path in ['tools/finalize_dispatch.ps1', '.github/workflows/governance.yml']:
            text = (ROOT/path).read_text(encoding='utf8')
            self.assertIn('verify-package', text)
            self.assertNotIn('execution_planner.py compile', text)
        preflight = (ROOT/'tools/do_job_preflight.ps1').read_text(encoding='utf8')
        self.assertIn('planner_entry_required', preflight)
        self.assertIn('canonical_mutations_allowed', preflight)

    def test_thin_intent_has_no_hand_authored_mechanical_scope_or_skill_set(self):
        from tools.execution_planner import validate_intent
        from tests.test_execution_planner import metadata, intent
        source = intent()
        self.assertEqual(source, validate_intent(metadata(), source))
        for field in ('scope_paths', 'use_skills', 'required_skills'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_intent({**metadata(), field: 'caller-selected'}, source)

    def test_selected_rule_audit_covers_planner_product_regressions(self):
        # This selected Skill's existing responsibility check owns the new
        # governance product regressions; generic CI does not add a domain suite.
        suite = unittest.defaultTestLoader.loadTestsFromName('tests.test_execution_planner')
        expected = suite.countTestCases()
        self.assertGreaterEqual(expected, 24)
        result = unittest.TestResult(); suite.run(result)
        self.assertEqual(expected, result.testsRun)
        self.assertFalse(result.failures, result.failures)
        self.assertFalse(result.errors, result.errors)
        print('execution_planner_product: ' + str(result.testsRun) + ' PASS')


if __name__ == "__main__":
    unittest.main()
