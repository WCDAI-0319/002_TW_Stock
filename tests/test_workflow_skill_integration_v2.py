import json
import copy
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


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

    def test_verified_terminal_unit_union_keeps_optimize_and_major_predicates(self):
        from tools import execution_planner as ep, skill_router as sr
        from tests.test_execution_planner import ResearchPlannerCompatibilityTests
        fixture=ResearchPlannerCompatibilityTests();plan=fixture.compile_research()
        md,_,_=fixture.research_fixture()
        md=ep.compiled_metadata(md,plan,root=ROOT)
        # A published-package boundary is covered separately with real Git;
        # this fixture isolates the actual Skill declaration/selection behavior.
        with patch.object(sr,'_terminal_unit_plan',return_value=(plan,md),create=True):
            required=sr.completion_project_skills(ROOT,md,ep._policy(ROOT))
            self.assertIn('SKILLS/optimize/SKILL.md',required)
            checks=sr.selected_check_commands(ROOT,md,ep._policy(ROOT))
            keys={c['skill']+':'+c['id'] for c in checks}
            self.assertIn('SKILLS/validation/SKILL.md:model_full_regressions',keys)
            self.assertIn('SKILLS/research/SKILL.md:research_full_regressions',keys)
            for selection in ('SKILLS/research/SKILL.md',md['use_skills']+', SKILLS/performance/SKILL.md',md['use_skills']+', SKILLS/optimize/SKILL.md'):
                with self.subTest(selection=selection),self.assertRaises(sr.RoutingError):
                    sr.selected_check_commands(ROOT,{**md,'use_skills':selection},ep._policy(ROOT))

    def test_caller_compiled_flag_cannot_supply_unpublished_or_foreign_units(self):
        from tools import execution_planner as ep,skill_router as sr
        from tests.test_execution_planner import ResearchPlannerCompatibilityTests
        fixture=ResearchPlannerCompatibilityTests();plan=fixture.compile_research()
        md,_,_=fixture.research_fixture();md=ep.compiled_metadata(md,plan,root=ROOT)
        with self.assertRaises(ValueError):sr.selected_check_commands(ROOT,md,ep._policy(ROOT))


class RunningCheckpointCITests(unittest.TestCase):
    """Use real Git authority objects; terminal completion is a separate path."""

    def setUp(self):
        from tests.test_execution_planner import compile_units, metadata, intent
        from tools import execution_planner as ep
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git('init', '--initial-branch=main')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'checkpoint fixture')
        self.save('base.txt', 'base')
        self.git('add', '.')
        self.git('commit', '-m', 'base')
        self.base = self.git('rev-parse', 'HEAD')
        self.md = {**metadata(), 'dispatch_base_commit': self.base}
        self.source = intent()
        text = '\n'.join(f'{k}: {v}' for k, v in self.md.items() if k != 'input_blob')
        text += '\n\n```execution-intent\n' + json.dumps(self.source) + '\n```\n'
        self.save('CENTRAL/CODEX_INPUT.md', text)
        self.md['input_blob'] = self.git('hash-object', '-w', 'CENTRAL/CODEX_INPUT.md')
        lock = {**self.md, 'status': 'RUNNING', 'executor_status': 'ACTIVE',
                'running_input_blob': self.md['input_blob'], 'running_main_base': self.base}
        self.state = lock
        self.save_state()
        self.git('add', '.')
        self.git('commit', '-m', 'original lock')
        self.lock = self.git('rev-parse', 'HEAD')
        plan = compile_units()
        plan['binding']['base_commit'] = self.base
        plan['binding']['input_blob'] = self.md['input_blob']
        ep._seal(plan)
        self.plan = plan
        path = 'TEMPORARY/PLANNER-FIXTURE/execution-plan.json'
        self.save(path, json.dumps(plan))
        blob = self.git('hash-object', '-w', path)
        self.state.update(execution_plan_path=path, execution_plan_blob=blob,
                          execution_plan_version=str(plan['version']),
                          execution_plan_sha256=plan['plan_sha256'])
        self.save_state()
        self.git('add', '.')
        self.git('commit', '-m', 'exact plan publication')
        self.publication = self.git('rev-parse', 'HEAD')
        self.md.update(status='RUNNING', dispatch_input_blob=self.md['input_blob'],
                       dispatch_lock_commit=self.lock,
                       execution_plan_dispatch_commit=self.publication)
        for k in ('execution_plan_path', 'execution_plan_blob', 'execution_plan_version', 'execution_plan_sha256'):
            self.md[k] = self.state[k]
        self.pointer = {'status': 'ACTIVE', 'task_id': self.md['task_id'],
                        'base_commit': self.base, 'current_task': self.md}
        self.save_pointer()

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.PIPE).decode('utf8').strip()

    def save(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf8')

    def save_pointer(self):
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', json.dumps(self.pointer))

    def save_state(self):
        self.save('CENTRAL/CODEX_JOB_STATE.md', '\n'.join(f'{k}: {v}' for k, v in self.state.items()) + '\n')

    def verify(self):
        from tools import skill_router
        return skill_router.verify_running_checkpoint(self.root, self.pointer)

    def test_true_running_checkpoint_needs_no_terminal_package(self):
        result = self.verify()
        self.assertEqual('RUNNING_CHECKPOINT', result['mode'])
        self.assertFalse(result['terminal_completion_verified'])
        self.assertNotIn('terminal_manifest', self.pointer)

    def test_compiled_metadata_uses_verifiers_single_canonical_plan(self):
        from tools import execution_planner as ep, skill_router
        manifest = {'status':'RUNNING','authorized_input_blob':self.md['input_blob']}
        verified = {**self.md, 'planner_compiled':'true', 'scope_paths':'exact canonical scope'}
        with patch.object(ep,'verify_package',return_value=({'status':'PASS'},verified)) as verify:
            result = skill_router._compiled_task_metadata(self.root,self.md,self.md['input_blob'],manifest=manifest,verify_checks=False)
        self.assertEqual(verified,result)
        self.assertTrue(verify.call_args.kwargs['return_compiled_metadata'])

    def test_duplicate_terminal_manifest_cannot_be_normalized_by_router(self):
        from tools import skill_router
        self.save('RESULTS/duplicate.json','{"execution_plan":{},"execution_plan":{}}')
        with self.assertRaises(ValueError):
            skill_router._compiled_task_metadata(self.root,self.md,self.md['input_blob'],'RESULTS/duplicate.json',verify_checks=False)

    def test_sparse_recovery_accepts_running_without_materializing_terminal(self):
        from tools import skill_router
        self.git('add', 'CENTRAL/ACTIVE_JOB_CONTRACT.json')
        self.git('commit', '-m', 'running checkpoint')
        self.git('sparse-checkout', 'init', '--no-cone')
        self.git('sparse-checkout', 'set', '/CENTRAL/')
        result = skill_router.prepare_ci_recovery(self.root)
        self.assertEqual('RUNNING_CHECKPOINT', result['mode'])
        self.assertEqual([], result['materialized_paths'])

    def test_root_task_base_or_status_mismatch_rejected(self):
        for key, value in [('task_id', 'foreign'), ('base_commit', 'c' * 40), ('status', 'COMPLETE')]:
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer[key] = value
                with self.assertRaises(ValueError): self.verify()
                self.pointer = original

    def test_dispatch_input_alias_or_exact_input_mismatch_rejected(self):
        for key in ('input_blob', 'dispatch_input_blob'):
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer['current_task'][key] = 'c' * 40
                with self.assertRaises((ValueError, subprocess.CalledProcessError)): self.verify()
                self.pointer = original

    def test_missing_each_plan_authority_field_rejected(self):
        for key in ('execution_plan_dispatch_commit', 'execution_plan_path', 'execution_plan_blob',
                    'execution_plan_version', 'execution_plan_sha256'):
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer['current_task'].pop(key)
                with self.assertRaises(ValueError): self.verify()
                self.pointer = original

    def test_mismatched_plan_blob_version_or_hash_rejected(self):
        for key, value in [('execution_plan_blob', 'c' * 40), ('execution_plan_version', '99'),
                           ('execution_plan_sha256', 'c' * 64)]:
            with self.subTest(key=key):
                original = copy.deepcopy(self.pointer)
                self.pointer['current_task'][key] = value
                with self.assertRaises(ValueError): self.verify()
                self.pointer = original

    def test_foreign_original_lock_rejected(self):
        self.pointer['current_task']['dispatch_lock_commit'] = self.base
        with self.assertRaises((ValueError, subprocess.CalledProcessError)): self.verify()

    def test_publication_with_mismatched_running_identity_rejected(self):
        self.state['running_input_blob'] = 'c' * 40
        self.save_state()
        self.git('add', 'CENTRAL/CODEX_JOB_STATE.md')
        self.git('commit', '-m', 'foreign publication identity')
        self.pointer['current_task']['execution_plan_dispatch_commit'] = self.git('rev-parse', 'HEAD')
        with self.assertRaises(ValueError): self.verify()

    def test_exact_same_lock_rebind_with_historical_blank_fields(self):
        current = copy.deepcopy(self.state)
        self.state.update(running_input_blob='c' * 40, running_main_base='d' * 40)
        self.save_state()
        self.git('add', 'CENTRAL/CODEX_JOB_STATE.md')
        self.git('commit', '-m', 'original pre-repair lock fixture')
        original_lock = self.git('rev-parse', 'HEAD')
        self.state = current
        self.save_state()
        with (self.root / 'CENTRAL/CODEX_JOB_STATE.md').open('a', encoding='utf8') as stream:
            stream.write('\nplanner_repair_original_lock_commit: ' + original_lock + '\n')
        self.git('add', 'CENTRAL/CODEX_JOB_STATE.md')
        self.git('commit', '-m', 'exact same-lock rebind fixture')
        self.pointer['current_task'].update(dispatch_lock_commit=original_lock,
                                           planner_rebind_commit=self.git('rev-parse', 'HEAD'))
        self.assertEqual('PASS', self.verify()['status'])
        self.pointer['current_task']['planner_rebind_commit'] = self.publication
        with self.assertRaises(ValueError): self.verify()

    def test_ci_running_executes_universal_integrity_without_terminal_completion(self):
        from tools import skill_router
        native_run = subprocess.run
        def integrity_run(argv, **kwargs):
            if 'fixture.integrity' in argv:
                return SimpleNamespace(returncode=0)
            return native_run(argv, **kwargs)
        with patch('tools.workflow_policy_projection.verify'), patch('tools.job_authority.load_effective_authority'), patch.object(skill_router, 'load_policy',
                return_value={'universal_ci_tests': ['fixture.integrity']}), patch.object(skill_router.subprocess, 'run',
                side_effect=integrity_run) as run:
            result = skill_router._completion_command(SimpleNamespace(command='ci', repo=str(self.root)))
        self.assertEqual('RUNNING_CHECKPOINT', result['mode'])
        self.assertIn('fixture.integrity', run.call_args.args[0])
        self.assertFalse(result['terminal_completion_verified'])

    def test_running_ci_keeps_existing_job_authorization_gate(self):
        from tools import skill_router
        with patch('tools.workflow_policy_projection.verify'), patch.object(skill_router, 'load_policy', return_value={}), \
                patch('tools.job_authority.load_effective_authority', side_effect=ValueError('active task mismatch')):
            with self.assertRaisesRegex(ValueError, 'active task mismatch'):
                skill_router._completion_command(SimpleNamespace(command='ci', repo=str(self.root)))

    def test_terminal_missing_package_is_still_rejected(self):
        from tools import skill_router
        self.pointer['status'] = self.pointer['current_task']['status'] = 'COMPLETE'
        self.save_pointer()
        with patch('tools.workflow_policy_projection.verify'), patch.object(skill_router, 'load_policy', return_value={}):
            with self.assertRaises((KeyError, ValueError)):
                skill_router._completion_command(SimpleNamespace(command='ci', repo=str(self.root)))

    def test_workflow_terminal_plan_verification_remains_lifecycle_guarded(self):
        text = (ROOT / '.github/workflows/governance.yml').read_text(encoding='utf8')
        self.assertIn("$taskPointer.current_task.status -ne 'RUNNING'", text)
        self.assertIn('verify-package --repo . --manifest $taskPointer.terminal_manifest', text)


if __name__ == "__main__":
    unittest.main()
