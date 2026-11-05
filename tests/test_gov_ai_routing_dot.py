"""All 27 approved ingress regressions, with stateless manual-runtime boundaries."""
import copy
import json
from pathlib import Path
import unittest

from tools.gov_ai_routing_audit import audit, scope_conflicts
from tools.job_authority import load_effective_authority
from tools.job_controller import resolve_supervisor_action
from tools.jev_checkpoints import CheckpointError
from tools.work_unit_router import NON_AUTOMATIC, PROFILES, PROFILE_DETAILS, WorkUnit, route_work_unit
from tests.test_host_execution_evidence import fixed_job45_authority

ROOT = Path(__file__).resolve().parents[1]
TASK = 'GOV-AI-ROUTING-61SOL-DOT-SUPERVISOR-20261001'


def unit(**delta):
    args = dict(work_unit_id='U1', parent_task_id=TASK, goal='Verify routing boundary',
                task_type='bounded_semantic')
    args.update(delta)
    return WorkUnit(**args)


def auth(profile='ASTRA_XHIGH', **delta):
    args = dict(parent_task_id=TASK, work_unit_id='U1', profile=profile,
                authority='EXPLICIT_USER_COMMAND', unseal=True)
    args.update(delta)
    return args


def route(work=None, **delta):
    return route_work_unit(work or unit(), continuing_owner_handle='TW_9',
                           adviser=delta.pop('adviser', lambda _: {'result': {'choice': 'NEED_MORE_EVIDENCE'}}),
                           **delta)


class ApprovedRoutingRegressionTests(unittest.TestCase):
    def decide(self, entry='DOT', state=None, **evidence):
        state = state or {'task_id':TASK, 'status':'READY', 'mainline_job':'JOB4_5',
                         'base_commit':'b'*40, 'expected_base_commit':'b'*40,
                         'input_hash':'a'*40, 'expected_input_hash':'a'*40}
        return resolve_supervisor_action(state, fixed_job45_authority(),
                                         {'entry':entry, **evidence})

    def test_01_mechanical(self):
        self.assertEqual('LUNA_MEDIUM', route(unit(task_type='mechanical'))['effective_profile'])

    def test_02_fixed_replay(self):
        self.assertEqual('TERRA_MEDIUM', route(unit(task_type='fixed_replay'))['effective_profile'])

    def test_03_ordinary_research_implementation_sol_high(self):
        for kind in ('ordinary_research', 'implementation', 'bug_fix', 'bounded_semantic'):
            result = route(unit(task_type=kind))
            self.assertEqual('SOL_HIGH', result['effective_profile'])
            self.assertEqual('gpt-6.1-sol', result['recommended_model_class'])
        for profile, effort in [('SOL_HIGH', 'high'), ('SOL_XHIGH', 'xhigh')]:
            result = route(user_runtime_override=profile,
                           verified_runtime={'model':'gpt-6.1-sol', 'reasoning':effort,
                                             'source':'HOST_RUNTIME_PROBE', 'available':True})
            self.assertTrue(result['effective_model_and_reasoning']['verified'])

    def test_04_hard_causal(self):
        self.assertEqual('SOL_XHIGH', route(unit(task_type='hard_causal'))['effective_profile'])

    def test_05_pit_semantics(self):
        self.assertEqual('SOL_XHIGH', route(unit(task_type='pit_semantics'))['effective_profile'])

    def test_06_cross_module_transfer(self):
        self.assertEqual('SOL_XHIGH', route(unit(task_type='cross_module_transfer'))['effective_profile'])

    def test_07_governance_repair(self):
        self.assertEqual('SOL_XHIGH', route(unit(task_type='governance_repair'))['effective_profile'])

    def test_08_architecture(self):
        for kind in ('architecture', 'architecture_ceiling', 'terminal_integration'):
            self.assertEqual('SOL_XHIGH', route(unit(task_type=kind))['effective_profile'])

    def test_09_three_interacting_modules(self):
        result = route(unit(interaction_depth=3))
        self.assertEqual('SOL_XHIGH', result['effective_profile'])
        self.assertEqual('ASTRA_XHIGH', result['manual_escalation_recommended'])

    def test_10_evidence_conflict(self):
        result = route(unit(evidence_conflict=True))
        self.assertEqual('SOL_XHIGH', result['effective_profile'])
        self.assertIn('contradictory_evidence', result['manual_escalation_reason'])

    def test_11_sol_max_level5_automatic(self):
        self.assertIn('SOL_MAX', PROFILES)
        self.assertNotIn('SOL_MAX', NON_AUTOMATIC)

    def test_12_astra_xhigh_manual_only(self):
        self.assertIn('ASTRA_XHIGH', NON_AUTOMATIC)
        with self.assertRaises(CheckpointError): route(user_runtime_override='ASTRA_XHIGH')

    def test_13_astra_max_manual_only(self):
        self.assertIn('ASTRA_MAX', NON_AUTOMATIC)
        with self.assertRaises(CheckpointError): route(user_runtime_override='ASTRA_MAX')

    def test_14_pro_manual_only(self):
        self.assertIn('PRO', NON_AUTOMATIC)
        with self.assertRaises(CheckpointError): route(user_runtime_override='PRO')

    def test_15_jev_recommendation_never_activates(self):
        for profile in NON_AUTOMATIC:
            for choice in (profile, 'RECOMMEND_' + profile):
                result = route(unit(task_type='architecture'),
                               adviser=lambda _, c=choice: {'result':{'choice':c, 'rationale':'material uncertainty'}, 'confidence':.99})
                self.assertEqual('SOL_XHIGH', result['effective_profile'])
                self.assertEqual(profile, result['manual_escalation_recommended'])
                self.assertFalse(result['manual_authorization_present'])
                self.assertIsNotNone(result['manual_escalation_reason'])

    def test_16_exact_user_command_allows_unit(self):
        for profile in NON_AUTOMATIC:
            result = route(user_runtime_override=profile, user_runtime_authorization=auth(profile))
            self.assertEqual(profile, result['effective_profile'])
            self.assertTrue(result['manual_authorization_present'])
            self.assertEqual('START_READY', self.decide(requested_profile=profile, work_unit_id='U1',
                                                       user_runtime_authorization=auth(profile))['action'])

    def test_17_manual_authorization_cannot_carry(self):
        for changed in (unit(work_unit_id='U2'), unit(parent_task_id='NEXT_TASK')):
            with self.assertRaises(CheckpointError):
                route(changed, user_runtime_override='ASTRA_XHIGH', user_runtime_authorization=auth())
        self.assertEqual('SOL_HIGH', route()['effective_profile'])
        for wrong in (auth(authority='JEV_ADVICE'), auth(work_unit_id='U2'), auth(parent_task_id='OLD_TASK')):
            self.assertEqual('USER_GATE', self.decide(requested_profile='ASTRA_XHIGH', work_unit_id='U1',
                                                      user_runtime_authorization=wrong)['action'])

    def test_18_manual_runtime_unavailable_keeps_useful_work(self):
        for profile in NON_AUTOMATIC:
            result = route(unit(task_type='architecture'), user_runtime_override=profile,
                           user_runtime_authorization=auth(profile), available_profiles=PROFILES)
            self.assertEqual('SOL_XHIGH', result['effective_profile'])
            self.assertEqual('MANUAL_RUNTIME_UNAVAILABLE_AUTOMATIC_FALLBACK', result['deterministic_override'])
            result = route(unit(task_type='architecture'), user_runtime_override=profile,
                           user_runtime_authorization=auth(profile),
                           verified_runtime={'source':'HOST_RUNTIME_PROBE', 'available':False})
            self.assertEqual('SOL_XHIGH', result['effective_profile'])
            self.assertTrue(result['manual_runtime_unavailable_verified'])
            self.assertFalse(result['effective_model_and_reasoning']['verified'])
        self.assertEqual('START_READY', self.decide(manual_escalation_recommended='PRO')['action'])

    def test_19_dot_cannot_bypass_runtime(self):
        for profile in NON_AUTOMATIC:
            self.assertEqual('USER_GATE', self.decide('DOT', requested_profile=profile, work_unit_id='U1')['action'])
        self.assertEqual('REJECT_CONFLICT', self.decide('DOT', requested_profile='SOL_HIGH', nonautomatic_runtime=True)['action'])

    def test_20_manual_codex_cannot_bypass_runtime(self):
        for profile in NON_AUTOMATIC:
            self.assertEqual('USER_GATE', self.decide('manual', requested_profile=profile, work_unit_id='U1')['action'])

    def test_21_entry_permission_equivalence(self):
        scenarios = ({}, {'requested_profile':'ASTRA_XHIGH', 'work_unit_id':'U1'},
                     {'request_2026_outcomes':True}, {'requested_job':'JOB5'},
                     {'ci_pending':True}, {'active_holdings':16},
                     {'requested_profile':'ASTRA_XHIGH', 'work_unit_id':'U1', 'user_runtime_authorization':auth()})
        for evidence in scenarios:
            self.assertEqual(self.decide('DOT', **evidence), self.decide('manual', **evidence))

    def test_22_current_supervisor_ownership(self):
        self.assertEqual('PASS', audit(ROOT)['status'])
        policy = json.loads((ROOT / 'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf-8'))
        self.assertEqual('DOT', policy['continuation']['current_actor'])
        self.assertEqual('VENDOR_INDEPENDENT_DETERMINISTIC', policy['continuation']['permission_layer'])

    def test_23_historical_evidence_protected(self):
        for path in ('RESULTS/old.md', 'HISTORY/backup/old/original.md', 'DATA/derived/old/evidence.json'):
            self.assertEqual([path], scope_conflicts([path]))
        self.assertEqual('PASS', audit(ROOT)['status'])

    def test_24_single_writer_running_lock(self):
        state = {'task_id':TASK, 'status':'RUNNING', 'executor_status':'ACTIVE', 'mainline_job':'JOB4_5',
                 'base_commit':'b'*40, 'expected_base_commit':'b'*40, 'input_hash':'a'*40, 'expected_input_hash':'a'*40}
        self.assertFalse(self.decide(state=state)['writer_start_allowed'])
        self.assertEqual('REJECT_CONFLICT', self.decide(state=state, request_new_writer=True)['action'])
        state['executor_status'] = 'INTERRUPTED'
        self.assertEqual('WAIT_EXTERNAL_OR_CI', self.decide(state=state, recovery_verified=True)['action'])
        from tests.test_host_execution_evidence import host_fixture
        with host_fixture(state) as (_,observation,*_):
            self.assertEqual('RESUME_INTERRUPTED', self.decide(state=state, host_execution=observation)['action'])
        state['input_hash'] = 'c'*40
        self.assertEqual('REJECT_CONFLICT', self.decide(state=state, recovery_verified=True)['action'])

    def test_25_strategy_candidate_kpi_job_semantics_protected(self):
        for path in ('MODEL/LATEST_MODEL.md', 'CODE/research.py', 'CENTRAL/SPEC.md', 'CENTRAL/ROADMAP.md',
                     'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'):
            self.assertEqual([path], scope_conflicts([path]))
        self.assertEqual('PASS', audit(ROOT)['status'])

    def test_26_2026_sealed_and_existing_hard_guards(self):
        self.assertEqual('USER_GATE', self.decide(request_2026_outcomes=True)['action'])
        self.assertEqual('USER_GATE', self.decide(freeze_or_production=True)['action'])
        self.assertEqual('USER_GATE', self.decide(requested_job='JOB5')['action'])
        self.assertEqual('REJECT_CONFLICT', self.decide(active_holdings=16)['action'])
        self.assertEqual('START_READY', self.decide(active_holdings=15, daily_actions=80)['action'])
        self.assertEqual('REJECT_CONFLICT', self.decide(g_change_disposition='G_DEFENSE_INFERIOR_REJECT')['action'])

    def test_27_rule_integrity_zero_unresolved(self):
        result = audit(ROOT)
        self.assertEqual('PASS', result['status'])
        self.assertEqual(0, result['total_unresolved'])


if __name__ == '__main__':
    unittest.main()
