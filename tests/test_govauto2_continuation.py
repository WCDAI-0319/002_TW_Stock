"""Public authority/resolver regressions from the approved GOVAUTO2 ingress."""
import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools.job_authority import load_effective_authority
from tools.job_controller import resolve_supervisor_action
from tests import test_terminal_workflow_reliability as terminal_fixture
from tests.test_jev_checkpoints import complete_manifest
from tests.test_host_execution_evidence import fixed_job45_authority

ROOT = Path(__file__).resolve().parents[1]


class ComposedAuthorityTests(unittest.TestCase):
    def test_reads_objectives_and_limits_from_canonical_owners(self):
        authority = fixed_job45_authority()
        self.assertEqual('JOB4_5', authority['job'])
        self.assertEqual(15, authority['spec']['maximum_active_holdings'])
        self.assertIsNone(authority['spec']['maximum_daily_actions'])
        self.assertEqual('EXECUTION_EFFICIENCY_WITH_ECONOMIC_RETENTION', authority['job_rules']['objective'])

    def test_live_thin_terminal_rejects_legacy_manifest_and_accepts_current_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'tools/.runtime/codex').mkdir(parents=True)
            (root/'CENTRAL').mkdir(); (root/'RESULTS').mkdir()
            shutil.copy2(ROOT/'tools/jev_checkpoints.py',root/'tools/jev_checkpoints.py')
            # Isolate Jev schema compatibility; modern Skill receipts have their
            # own Git-backed end-to-end regression in test_lean_validation.
            policy=json.loads((ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json').read_text(encoding='utf-8'))
            policy.pop('skill_responsibility',None)
            (root/'CENTRAL/SKILL_ROUTING_POLICY.json').write_text(json.dumps(policy),encoding='utf-8')
            task=terminal_fixture.TASK_ID
            (root/'tools/.runtime/codex/CODEX_INPUT.md').write_text(f'task_id: {task}\ntask_class: governance_repair\n',encoding='utf-8')
            (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps({'schema_version':3,'task_id':task}),encoding='utf-8')
            evidence=root/'RESULTS/evidence.md'
            evidence.write_text(f'Task: {task}\nStatus: COMPLETE\njev_checkpoint_manifest: RESULTS/checkpoints.json\n',encoding='utf-8')
            manifest=complete_manifest()
            manifest_path=root/'RESULTS/checkpoints.json'
            manifest_path.write_text(json.dumps(manifest),encoding='utf-8')
            result=terminal_fixture.TerminalWorkflowReliabilityTests._validate(self,root,evidence)
            self.assertNotEqual(0,result.returncode)
            self.assertIn('requires Jev manifest schema 2',result.stderr+result.stdout)
            manifest['schema_version']=2
            manifest_path.write_text(json.dumps(manifest),encoding='utf-8')
            result=terminal_fixture.TerminalWorkflowReliabilityTests._validate(self,root,evidence)
            self.assertEqual(0,result.returncode,result.stderr+result.stdout)


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        self.authority = fixed_job45_authority()
        self.state = {'status':'READY','task_id':'T','mainline_job':'JOB4_5','input_hash':'a'*40,
                      'expected_input_hash':'a'*40,'base_commit':'b'*40,'expected_base_commit':'b'*40}

    def decide(self, *, state=None, evidence=None, authority=None):
        return resolve_supervisor_action(state or self.state, authority or self.authority, evidence or {})

    def test_ready_valid_job_starts(self):
        self.assertEqual('START_READY',self.decide()['action'])

    def test_running_never_starts_second_writer(self):
        self.state.update(status='RUNNING',executor_status='ACTIVE')
        self.assertEqual('MONITOR_RUNNING',self.decide()['action'])
        self.assertFalse(self.decide()['writer_start_allowed'])
        self.assertEqual('REJECT_CONFLICT',self.decide(evidence={'request_new_writer':True})['action'])

    def test_resume_recoverable_same_task(self):
        self.state.update(status='RUNNING',executor_status='INTERRUPTED')
        self.assertEqual('WAIT_EXTERNAL_OR_CI',self.decide(evidence={'recovery_verified':True})['action'])
        from tests.test_host_execution_evidence import host_fixture
        with host_fixture(self.state) as (_,observation,*_):
            self.assertEqual('RESUME_INTERRUPTED',self.decide(evidence={'host_execution':observation})['action'])

    def test_pending_external_and_ci_are_waits(self):
        for kind in ['external_pending','ci_pending']:
            with self.subTest(kind=kind):
                result=self.decide(evidence={kind:True})
                self.assertEqual('WAIT_EXTERNAL_OR_CI',result['action'])
                self.assertFalse(result['notify_user'])

    def test_repairable_failure_continues_inside_running_lock(self):
        self.state.update(status='RUNNING',executor_status='ACTIVE')
        result=self.decide(evidence={'implementation_failed':True,'repairable':True})
        self.assertEqual('MONITOR_RUNNING',result['action'])
        self.assertEqual('CONTINUE_LAWFUL_WORK',result['executor_permission'])

    def test_task_complete_can_publish_same_job_delta(self):
        self.state['status']='COMPLETE'
        result=self.decide(evidence={'next_actions':[{'task_id':'NEXT','job':'JOB4_5','fingerprint':'f1','goal':'Validate existing chain accounting','acceptance':'Matched chain proof','prerequisites_met':True}], 'jev_review':{'state':'SKIPPED','skip_reason':'jev_unavailable'}})
        self.assertEqual('PUBLISH_NEXT_SAME_JOB_READY',result['action'])
        self.assertEqual('NEXT',result['next_action']['task_id'])

    def test_governance_terminals_cannot_automatically_chain(self):
        for status in ('COMPLETE','BLOCKED','FAILED'):
            for entry in ('manual','DOT'):
                with self.subTest(status=status,entry=entry):
                    self.state.update(status=status,task_id='GOV-ONE-SHOT',task_class='repository_cleanup')
                    result=self.decide(evidence={'entry':entry,'next_actions':[{'task_id':'GOV-NEXT'}]})
                    self.assertEqual('USER_GATE',result['action'])
                    self.assertEqual('NEW_GOVERNANCE_TASK_REQUIRES_EXPLICIT_USER_COMMAND',result['reason'])
                    self.assertFalse(result['writer_start_allowed'])

    def test_research_continuation_does_not_authorize_governance_expansion(self):
        self.assertEqual('USER_GATE',self.terminal(next_actions=[{'task_id':'GOV-NEW','task_class':'governance_repair'}])['action'])
        self.state.update(status='RUNNING',executor_status='ACTIVE')
        self.assertEqual('PROPOSED_SCOPE_EXPANSION',self.decide(evidence={'scope_expansion':True})['reason'])

    def test_capability_backlog_does_not_block_existing_lawful_research(self):
        for finding in ('HARDENING','CAPABILITY_GAP','EVIDENCE_ONLY','BACKLOG'):
            self.assertEqual('START_READY',self.decide(evidence={'finding_severity':finding,'host_observability_unavailable':True})['action'])

    def terminal(self, **changes):
        self.state['status']='COMPLETE'
        evidence={'next_actions':[{'task_id':'NEXT','job':'JOB4_5','fingerprint':'f1','goal':'Validate chain','acceptance':'Matched proof','prerequisites_met':True}],
                  'jev_review':{'state':'SKIPPED','skip_reason':'jev_unavailable'}}
        evidence.update(changes)
        return self.decide(evidence=evidence)

    def test_duplicate_fingerprint_is_not_republished(self):
        self.assertEqual('REJECT_CONFLICT',self.terminal(seen_fingerprints=['f1'])['action'])

    def test_exhaustion_requires_independent_evidence_and_review(self):
        proof={'serious_paths_exhausted':True,'exhaustion_evidence_verified':True,
               'jev_completion_review':{'verified':True,'no_material_path':True},'next_actions':[]}
        self.assertEqual('BLOCKED_EXHAUSTED',self.terminal(**proof)['action'])
        proof['jev_completion_review']={'unavailable':True}
        self.assertEqual('REJECT_CONFLICT',self.terminal(**proof)['action'])

    def test_reserved_kpi_freeze_cross_job_and_2026(self):
        for change in [{'primary_kpi_change':True},{'freeze_or_production':True},
                       {'requested_job':'JOB5'},{'request_2026_outcomes':True}]:
            with self.subTest(change=change):self.assertEqual('USER_GATE',self.decide(evidence=change)['action'])

    def test_g_defense_classification_and_matched_evidence(self):
        proof={'g_validation_verified':True,'g_validation_years':list(range(2017,2026)),
               'g_validation_dimensions':self.authority['spec']['g_validation_dimensions']}
        for disposition,action in [('G_DEFENSE_INFERIOR_REJECT','REJECT_CONFLICT'),
                                  ('G_DEFENSE_TRADEOFF_REQUIRES_USER','USER_GATE'),
                                  ('G_DEFENSE_EQUIVALENT_OR_BETTER','START_READY')]:
            with self.subTest(disposition=disposition):
                self.assertEqual(action,self.decide(evidence={**proof,'g_change_disposition':disposition})['action'])
        self.assertEqual('REJECT_CONFLICT',self.decide(evidence={'g_change_disposition':'G_DEFENSE_EQUIVALENT_OR_BETTER'})['action'])

    def test_job4_and_recursive_job_exhaustion_never_lowers_stage_floor(self):
        recursive = 'JOB7' if self.authority['roadmap'].get('roadmap_version') == 4 else 'JOB5'
        floor = self.authority['roadmap']['jobs'][recursive]['completion_cagr_floor']
        if floor is None:
            floor = self.authority['spec']['roadmap_v4_research']['historical_min_cagr_exclusive']
        for job,cagr in [('JOB4',.299),(recursive,floor-.001)]:
            with self.subTest(job=job):
                authority=copy.deepcopy(self.authority);authority['job']=job
                authority['job_rules']=authority['roadmap']['jobs'][job]
                self.state.update(mainline_job=job,status='COMPLETE')
                proof={'serious_paths_exhausted':True,'exhaustion_evidence_verified':True,
                       'jev_completion_review':{'verified':True,'no_material_path':True},'same_chain_cagr':cagr}
                if authority['job_rules'].get('requires_balanced_performance_targets'):
                    proof.update(full_period_evaluation_verified=True,
                                 matched_annual_returns={str(y): (cagr, .10) for y in authority['spec']['evaluation_years']},
                                 closed_holding_outcomes={'wins': 60, 'completed': 100, 'unknown': 0})
                self.assertEqual('USER_GATE',self.decide(authority=authority,evidence=proof)['action'])

    def test_annual_deficit_candidate_continues_then_exhaustion_is_user_gate(self):
        self.state.update(status='RUNNING',executor_status='ACTIVE')
        evidence={'aggregate_beats_benchmark':True,'annual_deficits':[2020]}
        result=self.decide(evidence=evidence)
        self.assertEqual('MONITOR_RUNNING',result['action'])
        self.assertEqual('CANDIDATE_ONLY',result['candidate_disposition'])
        evidence.update(serious_paths_exhausted=True,exhaustion_evidence_verified=True,
                        jev_completion_review={'verified':True,'no_material_path':True})
        self.assertEqual('USER_GATE',self.decide(evidence=evidence)['action'])

    def test_holdings_ceiling_and_uncapped_daily_actions(self):
        self.assertEqual('REJECT_CONFLICT',self.decide(evidence={'active_holdings':16})['action'])
        for actions in (11,21,80):
            self.assertEqual('START_READY',self.decide(evidence={'active_holdings':15,'daily_actions':actions})['action'])

    def test_jackpot_dependence_is_candidate_only_with_exhausted_tradeoff_gate(self):
        self.state.update(status='RUNNING',executor_status='ACTIVE')
        evidence={'jackpot_dependence':True}
        self.assertEqual('CANDIDATE_ONLY',self.decide(evidence=evidence)['candidate_disposition'])
        evidence.update(serious_paths_exhausted=True,exhaustion_evidence_verified=True,
                        jev_completion_review={'verified':True,'no_material_path':True})
        self.assertEqual('USER_GATE',self.decide(evidence=evidence)['action'])

    def test_evidence_dominant_same_job_baseline_adoption_is_lawful(self):
        self.assertEqual('START_READY',self.decide(evidence={'research_baseline_adoption':True,'evidence_dominant':True})['action'])
        self.assertEqual('USER_GATE',self.decide(evidence={'research_baseline_adoption':True,'evidence_dominant':False})['action'])

    def test_typed_jev_closure_needs_deterministic_corroboration(self):
        review={'state':'INVOKED','dispositions':{'NEXT':'CLOSED_BY_EVIDENCE'}}
        self.assertEqual('REJECT_CONFLICT',self.terminal(jev_review=review)['action'])
        for disposition in ['DO_NOW','DEFER','NO_ACTIONABLE_VALUE']:
            result=self.terminal(jev_review={'state':'INVOKED','dispositions':{'NEXT':disposition}})
            self.assertNotIn(result['action'],['JOB_COMPLETE','BLOCKED_EXHAUSTED'])

    def test_terminal_job_never_silently_reactivates(self):
        authority=copy.deepcopy(self.authority);authority['job_active']=False
        authority['pointer']['job_status']='COMPLETE'
        self.assertEqual('JOB_COMPLETE',self.decide(authority=authority)['action'])

    def test_blocked_job_is_not_misreported_as_completed(self):
        authority=copy.deepcopy(self.authority);authority['job_active']=False
        authority['pointer']['job_status']='BLOCKED'
        self.assertEqual('USER_GATE',self.decide(authority=authority)['action'])

    def test_manual_and_supervisor_permission_equivalence(self):
        self.assertEqual(self.decide(evidence={'entry':'manual'}),self.decide(evidence={'entry':'DOT'}))

    def test_stale_hash_and_base_fail_closed(self):
        for name in ('input_hash','base_commit'):
            with self.subTest(name=name):
                state={**self.state,name:'c'*40}
                self.assertEqual('REJECT_CONFLICT',self.decide(state=state)['action'])

    def test_explicit_open_authority_never_allows_backward_refit(self):
        authority=copy.deepcopy(self.authority);job=authority['spec']['2026_open_job'];authority['job']=job
        authority['job_rules']=authority['roadmap']['jobs'][job]
        self.state['mainline_job']=job
        self.assertEqual('USER_GATE',self.decide(authority=authority,evidence={'request_2026_outcomes':True})['action'])
        authority['authorization'].update({job.lower()+'_authorized':True,job.lower()+'_open_user_authorized':True})
        if authority['spec'].get('2026_separate_open_authority_required'):
            for owner in ('authorization', 'pointer'):
                authority[owner].update(mainline_job=job, uses_2026_outcomes=True)
        self.assertEqual('START_READY',self.decide(authority=authority,evidence={'request_2026_outcomes':True})['action'])
        self.assertEqual('REJECT_CONFLICT',self.decide(authority=authority,evidence={'backward_refit':True})['action'])

    def test_superseded_govauto1_cannot_execute(self):
        self.state['task_id']='GOV-AUTONOMOUS-JOB-EXECUTION-CONTRACT-20260930'
        self.assertEqual('REJECT_CONFLICT',self.decide()['action'])

    def test_material_remaining_path_prevents_false_exhaustion(self):
        self.assertEqual('REJECT_CONFLICT', self.terminal(
            serious_paths_exhausted=True, exhaustion_evidence_verified=True,
            jev_completion_review={'verified':True,'no_material_path':True})['action'])

    def test_job45_material_return_sacrifice_requires_user(self):
        self.assertEqual('USER_GATE', self.decide(evidence={'material_return_degradation':True})['action'])

    def test_nested_next_action_cannot_cross_reserved_boundary(self):
        action={'task_id':'NEXT','job':'JOB4_5','fingerprint':'f1','goal':'Open 2026',
                'acceptance':'Read outcomes','prerequisites_met':True,
                'action_evidence':{'request_2026_outcomes':True}}
        self.assertEqual('REJECT_CONFLICT', self.terminal(next_actions=[action])['action'])

    def test_completion_requires_matched_aggregate_and_same_chain_evidence(self):
        authority=copy.deepcopy(self.authority)
        # Exercise the legacy contract even on a current V4 checkout.
        authority['spec'].pop('roadmap_v4_research',None)
        authority['job']='JOB5'
        authority['job_rules']={'completion_cagr_floor':.5}
        self.state.update(mainline_job='JOB5',status='COMPLETE')
        proof={'job_objective_satisfied':True,'exhaustion_evidence_verified':True,
               'jev_completion_review':{'verified':True,'no_material_path':True},
               'same_chain_cagr':.51,'full_period_evaluation_verified':True,
               'same_chain_terminal_wealth':40.81,'aggregate_beats_benchmark':True}
        self.assertEqual('JOB_COMPLETE',self.decide(authority=authority,evidence=proof)['action'])
        self.assertEqual('USER_GATE',self.decide(authority=authority,evidence={**proof,'aggregate_beats_benchmark':False})['action'])
        proof.pop('same_chain_terminal_wealth')
        self.assertEqual('REJECT_CONFLICT',self.decide(authority=authority,evidence=proof)['action'])


if __name__=='__main__':unittest.main()
