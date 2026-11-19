import copy
import re
import unittest
from pathlib import Path

from tools.job_authority import load_effective_authority
from tools.job_controller import resolve_supervisor_action


ROOT = Path(__file__).resolve().parents[1]


class RoadmapV4Tests(unittest.TestCase):
    def setUp(self):
        self.authority = load_effective_authority(ROOT)

    def decide(self, job, **evidence):
        authority = copy.deepcopy(self.authority)
        authority.update(job=job, job_rules=authority['roadmap']['jobs'][job], job_active=True)
        authority['pointer']['mainline_job'] = job
        authority['authorization']['mainline_job'] = job
        state = dict(task_id='V4-TEST', status='READY', mainline_job=job,
                     base_commit='a'*40, expected_base_commit='a'*40,
                     input_hash='b'*40, expected_input_hash='b'*40)
        return resolve_supervisor_action(state, authority, evidence)

    def test_prospective_order_and_stage_floor(self):
        jobs = re.findall(r'^## Job ([0-9]+(?:\.[0-9]+)?)\s',
                          (ROOT/'CENTRAL/ROADMAP.md').read_text(encoding='utf8'), re.M)
        self.assertEqual(['4.5', '5', '6', '7', '8', '9'], jobs[-6:])
        for stage in range(5, 10):
            rules = self.authority['roadmap']['jobs'][f'JOB{stage}']
            self.assertIsNone(rules['completion_cagr_floor'])
            self.assertEqual(stage == 7, rules.get('requires_balanced_performance_targets', False))

    def test_v4_research_limit_does_not_cap_holdings(self):
        self.assertEqual('HOLDINGS_HARD_CEILING', self.decide('JOB4_5', active_holdings=16)['reason'])
        self.assertEqual('START_READY', self.decide('JOB5', active_holdings=35)['action'])
        self.assertEqual('INVALID_ACTIVE_HOLDINGS', self.decide('JOB5', active_holdings=-1)['reason'])

    def test_sealed_stages_and_separate_live_authority(self):
        self.authority['authorization'].update(job6_authorized=True, job6_open_user_authorized=True)
        for stage in range(5, 10):
            self.assertEqual('USER_GATE', self.decide(f'JOB{stage}', request_2026_outcomes=True)['action'])
        self.authority['authorization']['job9_authorized'] = True
        self.assertEqual('USER_GATE', self.decide('JOB9', request_2026_outcomes=True)['action'])
        self.authority['authorization']['job9_open_user_authorized'] = True
        self.assertEqual('USER_GATE', self.decide('JOB9', request_2026_outcomes=True)['action'])
        self.authority['authorization']['uses_2026_outcomes'] = True
        self.assertEqual('USER_GATE', self.decide('JOB9', request_2026_outcomes=True)['action'])
        self.authority['pointer']['uses_2026_outcomes'] = True
        self.assertEqual('START_READY', self.decide('JOB9', request_2026_outcomes=True)['action'])
        self.assertEqual('USER_GATE', self.decide('JOB8', request_live_execution=True)['action'])

    def test_comparison_requires_nine_strict_wins_and_balanced_targets(self):
        from tools.job_authority import evaluate_matched_history

        spec = self.authority['spec']
        outcomes = {'wins': 60, 'completed': 100, 'unknown': 3}
        annual = {str(year): (.51, .10) for year in range(2017, 2026)}
        result = evaluate_matched_history(spec, annual, outcomes)
        self.assertLess(result['terminal_multiple'], 70)
        self.assertEqual((.60, .63), (result['closed_holding_win_rate_lower'],
                                     result['closed_holding_win_rate_upper']))
        self.assertFalse(evaluate_matched_history(spec, annual)['historical_pass'])
        self.assertFalse(evaluate_matched_history(spec, annual,
                         dict(outcomes, wins=59))['historical_pass'])
        self.assertEqual(9, result['strict_wins'])
        self.assertTrue(result['historical_pass'])
        annual['2019'] = (.10, .10)
        annual['2020'] = (4, .10)
        tie = evaluate_matched_history(spec, annual, outcomes)
        self.assertGreater(tie['terminal_multiple'], result['terminal_multiple'])
        self.assertLess(tie['rank_key'], result['rank_key'])
        self.assertFalse(tie['historical_pass'])
        low = evaluate_matched_history(spec, {str(y): (.50, .10) for y in range(2017, 2026)}, outcomes)
        self.assertEqual(9, low['strict_wins'])
        self.assertFalse(low['historical_pass'])
        del annual['2025']
        with self.assertRaises(ValueError):
            evaluate_matched_history(spec, annual)

    def test_job5_can_close_architecture_research_with_unmet_historical_targets(self):
        proof = dict(job_objective_satisfied=True, exhaustion_evidence_verified=True,
                     jev_completion_review={'verified': True, 'no_material_path': True},
                     full_period_evaluation_verified=True, architecture_comparison_verified=True,
                     matched_annual_returns={str(y): (.20, .10) for y in range(2017, 2026)})
        result = self.decide('JOB5', **proof)
        self.assertEqual('JOB_COMPLETE', result['action'])
        self.assertFalse(result['historical_comparison']['historical_pass'])
        self.assertEqual('CANDIDATE_ONLY', result['candidate_disposition'])
        self.assertEqual('REJECT_CONFLICT', self.decide('JOB5', **{**proof, 'architecture_comparison_verified':False})['action'])
        self.assertEqual('USER_GATE', self.decide('JOB5', jackpot_dependence=True, **proof)['action'])
        exhausted = dict(serious_paths_exhausted=True, exhaustion_evidence_verified=True,
                         jev_completion_review={'verified': True, 'no_material_path': True})
        self.assertEqual('USER_GATE', self.decide('JOB5', unresolved_material_tradeoff=True, **exhausted)['action'])

    @staticmethod
    def completion_proof():
        return dict(job_objective_satisfied=True, exhaustion_evidence_verified=True,
                    jev_completion_review={'verified': True, 'no_material_path': True},
                    full_period_evaluation_verified=True)

    def test_sealed_job9_cannot_complete_even_without_an_explicit_outcome_request(self):
        self.assertEqual('USER_GATE', self.decide('JOB9', **self.completion_proof())['action'])
        self.authority['authorization'].update(job9_authorized=True, job9_open_user_authorized=True,
                                               uses_2026_outcomes=True)
        self.authority['pointer']['uses_2026_outcomes'] = True
        self.assertEqual('REJECT_CONFLICT', self.decide('JOB9', **self.completion_proof())['action'])
        result = self.decide('JOB9', oos_pair_verified=True, oos_pair_returns=(.12, .12), **self.completion_proof())
        self.assertEqual('USER_GATE', result['action'])
        self.assertFalse(result['oos_comparison']['strict_win'])
        self.assertEqual('JOB_COMPLETE', self.decide('JOB9', oos_pair_verified=True,
                                                    oos_pair_returns=(.13, .12), **self.completion_proof())['action'])

    def test_job7_requires_strict_cagr_and_inclusive_closed_holding_win_rate(self):
        for cagr, wins, expected in ((.51, 60, 'JOB_COMPLETE'), (.50, 60, 'USER_GATE'),
                                     (.51, 59, 'USER_GATE')):
            with self.subTest(cagr=cagr, wins=wins):
                annual = {str(y): (cagr, .10) for y in range(2017, 2026)}
                outcomes = {'wins': wins, 'completed': 100, 'unknown': 0}
                self.assertEqual(expected, self.decide('JOB7', matched_annual_returns=annual,
                                                       closed_holding_outcomes=outcomes,
                                                       **self.completion_proof())['action'])
