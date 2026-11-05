"""Synthetic phased-work regression; never runs a scientific strategy/replay."""
import copy
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tools import execution_planner as ep, jev_checkpoints as jev, work_unit_router as router
from tests.test_execution_planner import metadata, intent, unit

ROOT = Path(__file__).resolve().parents[1]


def work(name, phase=None, kind=None, runtime=None, inputs=None):
    row = unit(name, inputs=inputs)
    row.update(task_type='research', actions=[], outputs=['value'])
    if phase is not None:
        row.update(phase=phase, work_kind=kind)
    if runtime is not None:
        row['runtime_kind'] = runtime
    return row


def compile_rows(rows, adviser=None):
    source = intent()
    source['authority_envelope']['actions'] = []
    md = metadata()
    md['recommended_level'] = 'LEVEL_4'
    return ep.compile_plan(ROOT, md, source,
        {'reads': [], 'validations': [], 'mutations': [p for r in rows for p in r['mutates']], 'artifacts': []},
        units=rows, adviser=adviser)


class Job45GovernanceInteractionTests(unittest.TestCase):
    def compile_phases(self):
        rows = []
        prior = None
        for n in range(6):
            phase = 'PHASE_' + str(n)
            for kind, runtime in [('SOURCE_BUILD', 'BOUNDED_IMPLEMENTATION'),
                                  ('FIXED_REPLAY', 'FIXED_REPLAY'),
                                  ('REGISTRATION', 'BOUNDED_RESEARCH'),
                                  ('DETERMINISTIC_COVERAGE', 'DETERMINISTIC_METRICS')]:
                name = phase + '_' + kind
                inputs = {'prior': {'unit': prior, 'projection': ['value']}} if prior else {}
                rows.append(work(name, phase, kind, runtime, inputs))
                prior = name
            review = work(phase + '_REVIEW', phase, 'INDEPENDENT_REVIEW',
                          inputs={'phase_result': {'unit': prior, 'projection': ['value']}})
            review.update(task_type='governance_audit', material_review={
                'decision_effect': 'May reject the completed phase before the next material decision',
                'evidence_hashes': {'phase_result': ep.digest(phase)}})
            rows.append(review)
            prior = review['unit_id']
        terminal = work('TERMINAL', inputs={'review': {'unit': prior, 'projection': ['value']}})
        terminal['task_type'] = 'release'
        rows.append(terminal)
        try:
            return compile_rows(rows), rows
        except ep.PlanError as error:
            self.fail('The existing compiler must accept and batch phase facts: ' + str(error))

    def test_same_phase_work_batches_and_material_reviews_bound_the_next_phase(self):
        plan, atomic = self.compile_phases()
        self.assertLessEqual(len(plan['units']), 13)
        self.assertLess(len(plan['units']), 42)
        self.assertLess(len(plan['execution_waves']), 37)
        self.assertEqual(6, sum(u.get('work_kind') == 'INDEPENDENT_REVIEW' for u in plan['units']))
        self.assertLess(6, 18)
        represented = []
        for row in plan['units']:
            represented.extend(r['unit_id'] for r in row.get('batch_members', [row]))
        self.assertCountEqual([r['unit_id'] for r in atomic], represented)
        self.assertEqual('PASS', ep.verify_derived_plan(ROOT, plan)['status'])
        ledger = ep.ExecutionLedger(plan)
        for name in plan['order']:
            row = plan['units_by_id'][name]
            ledger.record_unit(name, {key: 1 for key in row['outputs']},
                               runtime_profile=row['runtime']['effective_profile'])
        self.assertEqual(len(plan['units']), len(plan['ledger']['executions']))
        first = plan['order'][0]
        old = copy.deepcopy(plan['ledger']['units'])
        ledger.replan(first, 'OUTPUT_EQUIVALENT', reason='Unchanged consumed phase outputs',
                      outputs=old[first]['outputs'])
        self.assertTrue(all(r['state'] == 'DONE' for r in plan['ledger']['units'].values()))
        changed = dict(old[first]['outputs'])
        consumer = next(r for r in plan['units'] if any(i['unit'] == first for i in r['inputs'].values()))
        consumed_field = next(i['projection'][0] for i in consumer['inputs'].values() if i['unit'] == first)
        changed[consumed_field] = 2
        ledger.replan(first, 'SELECTIVE_INVALIDATION', reason='One actual consumed phase field changed',
                      outputs=changed)
        self.assertTrue(any(r['state'] != 'DONE' for n, r in plan['ledger']['units'].items() if n != first))
        with self.assertRaises(ep.PlanError):
            ep.verify_terminal(plan, {})

    def test_a_micro_review_requires_evidence_of_decision_effect(self):
        review = work('MICRO_REVIEW', 'PHASE_A', 'INDEPENDENT_REVIEW')
        review['task_type'] = 'governance_audit'
        with self.assertRaisesRegex(ep.PlanError, 'material review'):
            compile_rows([review])

    def test_a_new_phased_branch_needs_current_decision_effect_evidence(self):
        source = intent()
        source['authority_envelope']['actions'] = []
        source['dynamic_branches'] = {'FOLLOWUP': {'paths': ['RESULTS/**'],
            'actions': [], 'task_type': 'research'}}
        plan = ep.compile_plan(ROOT, metadata(), source,
            {'reads': [], 'validations': [], 'mutations': [], 'artifacts': []},
            units=[work('BASE', 'BASE_PHASE', 'SOURCE_BUILD', 'FIXED_REPLAY'),
                   work('BASE2', 'BASE_PHASE', 'REGISTRATION', 'BOUNDED_RESEARCH',
                        {'base': {'unit': 'BASE', 'projection': ['value']}})])
        baseline_id = plan['order'][0]
        baseline_contract = copy.deepcopy(plan['units_by_id'][baseline_id])
        branch = work('FOLLOWUP', 'NEXT_PHASE', 'SEMANTIC_DECISION', 'BOUNDED_RESEARCH')
        branch['inputs'] = {'baseline': {'unit': baseline_id, 'projection': ['BASE__value']}}
        with self.assertRaisesRegex(ep.PlanError, 'decision effect'):
            ep.ExecutionLedger(plan).instantiate('FOLLOWUP', branch, reason='A different label alone')
        branch['branch_effect'] = {
            'decision_effect': 'Resolve a newly evidenced contradiction before the next milestone',
            'evidence_hashes': {'contradiction': ep.digest('bounded contradiction')}}
        ep.ExecutionLedger(plan).instantiate('FOLLOWUP', branch, reason='Exact bounded evidence')
        ep.verify_derived_plan(ROOT, plan)
        self.assertEqual(baseline_contract, plan['units_by_id'][baseline_id])
        widened = copy.deepcopy(branch)
        widened.update(unit_id='UNAUTHORIZED', mutates=['MODEL/LATEST_MODEL.md'],
                       side_effects=['MODEL/LATEST_MODEL.md'])
        with self.assertRaisesRegex(ep.PlanError, 'dynamic path widened'):
            ep.ExecutionLedger(plan).instantiate('FOLLOWUP', widened, reason='Proof cannot widen authority')

    def test_batching_cannot_cross_a_material_review_dependency(self):
        a = work('A', 'PHASE_A', 'SOURCE_BUILD', 'BOUNDED_IMPLEMENTATION')
        review = work('REVIEW', 'PHASE_A', 'INDEPENDENT_REVIEW',
                      inputs={'a': {'unit': 'A', 'projection': ['value']}})
        review.update(task_type='governance_audit', material_review={
            'decision_effect': 'A material permission/risk finding must precede B',
            'evidence_hashes': {'a': ep.digest('a')}})
        b = work('B', 'PHASE_A', 'FIXED_REPLAY', 'FIXED_REPLAY',
                 {'review': {'unit': 'REVIEW', 'projection': ['value']}})
        with self.assertRaisesRegex(ep.PlanError, 'dependency|boundary|cycle'):
            compile_rows([a, review, b])

    def test_four_capability_levels_and_pit_escalation_are_independent_of_parent_ceiling(self):
        rows = [work('METADATA', runtime='MECHANICAL_METADATA'),
                work('REPLAY', runtime='FIXED_REPLAY'),
                work('RESEARCH', runtime='BOUNDED_RESEARCH'),
                work('PIT', runtime='FIXED_REPLAY')]
        rows[-1]['semantic_risks'] = ['PIT_SOURCE_SEMANTICS']
        try:
            plan = compile_rows(rows)
        except ep.PlanError as error:
            self.fail('Capability facts must retain selected Skills and semantic-risk escalation: ' + str(error))
        self.assertEqual(['LUNA_MEDIUM', 'TERRA_MEDIUM', 'SOL_HIGH', 'SOL_XHIGH'],
                         [plan['units_by_id'][r['unit_id']]['runtime']['effective_profile'] for r in rows])
        self.assertEqual(ep._unit_skills(rows[1], ep._policy(ROOT)), plan['units_by_id']['REPLAY']['skills'])
        forged = copy.deepcopy(plan)
        forged['units_by_id']['PIT']['runtime']['effective_profile'] = 'TERRA_MEDIUM'
        ep._seal(forged)
        with self.assertRaises(ep.PlanError):
            ep.verify_derived_plan(ROOT, forged)

    def test_override_or_available_host_cannot_lower_the_semantic_floor(self):
        risk = router.WorkUnit('PIT', 'FIXTURE', 'Exact PIT semantic certification', 'pit_semantics')
        preference = router.route_work_unit(risk, continuing_owner_handle='writer',
            planner_deterministic_floor=True, user_runtime_override='TERRA_MEDIUM')
        self.assertFalse(preference['semantic_floor_satisfied'])
        self.assertFalse(preference['effective_model_and_reasoning']['verified'])
        for kwargs in ({'user_runtime_override': 'TERRA_MEDIUM', 'verified_runtime': {
                           'source': 'HOST_RUNTIME_PROBE', 'available': True,
                           'model': 'gpt-6-luna', 'reasoning': 'medium'}},
                       {'available_profiles': ['LUNA_MEDIUM', 'TERRA_MEDIUM']}):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, 'floor|capab'):
                router.route_work_unit(risk, continuing_owner_handle='writer',
                    planner_deterministic_floor=True, **kwargs)

    def test_capability_labels_cannot_downgrade_actual_semantic_owners(self):
        for path in ('MODEL/LATEST_MODEL.md', 'DATA/SOURCE_MANIFEST.md', 'tools/execution_planner.py'):
            row = work('FORGED', runtime='FIXED_REPLAY')
            row['mutates'] = row['side_effects'] = [path]
            floor, _ = router.minimum_floor(ep._runtime_unit(metadata(), row), ROOT)
            self.assertEqual('SOL_XHIGH', floor, path)

    def test_a_canonical_writer_records_its_configured_native_profile_and_the_lower_floor(self):
        row = work('WRITE', runtime='BOUNDED_IMPLEMENTATION')
        row['task_type'] = 'code_workflow'
        row['mutates'] = row['side_effects'] = ['tools/synthetic_output_fixture.py']
        plan = compile_rows([row])
        decision = plan['units_by_id']['WRITE']['runtime']
        self.assertEqual('SOL_HIGH', decision['minimum_model_floor'])
        self.assertEqual('SOL_XHIGH', decision['effective_profile'])
        record = ep.ExecutionLedger(plan).record_unit('WRITE', {'value': 1}, runtime_profile='SOL_XHIGH')
        self.assertEqual('CONTINUING_WRITER_CONFIGURED_PROFILE', record['escalation_reason'])
        audit_record = {**record, 'native_runtime': {'model': 'gpt-6.1-sol', 'reasoning': 'xhigh'}}
        self.assertEqual('PASS', router.audit_runtime_execution([decision], {'WRITE': audit_record}, ROOT)['status'])

    def test_jev_named_choices_are_guarded_and_secret_metadata_is_not_retained(self):
        scope = {'question': 'Choose a lawful phase ordering',
                 'choices': {'A_FIRST': 'A then B', 'B_FIRST': 'B then A'}}
        def checkpoint(adviser):
            return jev.evaluate_checkpoint(checkpoint='MULTI_PATH_NEXT_ACTION',
                input_scope=scope, evidence_hashes={'scope': ep.digest(scope)},
                deterministic_facts={'authority_change_permitted': False}, adviser=adviser)
        illegal = checkpoint(lambda _: {'result': {'choice': 'AUTHORIZE_JOB5'}, 'confidence': .9})
        self.assertEqual('SKIPPED', illegal['state'])
        valid = checkpoint(lambda _: {'result': {'choice': 'A_FIRST',
            'probabilities': {'A_FIRST': .6, 'B_FIRST': .3, 'NEED_MORE_EVIDENCE': .1},
            'ranked_choices': ['A_FIRST', 'B_FIRST', 'NEED_MORE_EVIDENCE']}, 'confidence': .7,
            'service_metadata': {'model': 'jev-1.13.0', 'status': 'SUCCESS',
                                 'api_key': 'fixture-secret-do-not-retain'}})
        self.assertTrue(valid['jev_invoked'])
        self.assertNotIn('fixture-secret-do-not-retain', json.dumps(valid))
        self.assertNotIn('api_key', valid.get('service_metadata', {}))
        malformed = checkpoint(lambda _: {'result': {'choice': 'A_FIRST',
            'probabilities': {'A_FIRST': .1, 'B_FIRST': .9},
            'ranked_choices': ['A_FIRST', 'B_FIRST']}, 'confidence': .8})
        self.assertEqual('SKIPPED', malformed['state'])

    def test_focused_native_review_uses_its_sole_declared_output(self):
        native = {'source': 'NATIVE_TURN_CONTEXT', 'thread_id': 'child', 'turn_id': 'turn',
                  'parent_thread_id': 'parent', 'agent_path': '/root/review', 'unit_id': 'REVIEW'}
        result = {'status': 'PASS', 'unresolved_findings': 0,
                  'source_bindings': {'tools/execution_planner.py': {'hash_mode': 'UTF8_LF', 'sha256': 'a'*64}}}
        plan = {'units_by_id': {'REVIEW': {'outputs': ['review']}},
                'ledger': {'units': {'REVIEW': {'state': 'DONE', 'native_runtime': native,
                                               'outputs': {'review': result}}}}}
        manifest = {'schema_version': 3, 'task_id': 'TASK', 'authorized_input_blob': 'a'*40,
                    'base_commit': 'b'*40, 'executor_thread_id': 'parent',
                    'terminal_path_review': {'task_id': 'TASK', 'input_blob': 'a'*40,
                        'base_commit': 'b'*40, 'kind': 'INDEPENDENT_REVIEW', 'result': 'PASS',
                        'unresolved_findings': 0, 'source_bindings': result['source_bindings'],
                        'native_runtime': native}}
        jev.audit_manifest(manifest, resolved_plan=plan)
        plan['units_by_id']['REVIEW']['outputs'] = ['review', 'other']
        with self.assertRaises(jev.CheckpointError):
            jev.audit_manifest(manifest, resolved_plan=plan)
        plan['units_by_id']['REVIEW']['outputs'] = ['result', 'other']
        plan['ledger']['units']['REVIEW']['outputs'] = {'result': result, 'other': {'status': 'NG'}}
        with self.assertRaises(jev.CheckpointError):
            jev.audit_manifest(manifest, resolved_plan=plan)

    def test_terminal_pointer_packaging_preserves_semantics_and_scope(self):
        pointer = {'schema_version': 3, 'owner': 'CENTRAL/ACTIVE_JOB_CONTRACT.json',
                   'status': 'COMPLETE', 'task_id': 'TASK', 'base_commit': 'b'*40,
                   'mainline_job': 'JOB4_5', 'uses_2026_outcomes': False,
                   'current_task': {'task_id': 'TASK', 'status': 'COMPLETE',
                       'input_blob': 'a'*40, 'dispatch_base_commit': 'b'*40,
                       'execution_plan_blob': 'c'*40, 'execution_plan_dispatch_commit': 'd'*40,
                       'execution_plan_sha256': 'e'*64, 'scope_paths': 'RESULTS/TASK.json'}}
        path = 'CENTRAL/ACTIVE_JOB_CONTRACT.json'
        raw = json.dumps(pointer).encode()
        identity = ep.ExecutionLedger._task_pointer_identity(path, raw)
        self.assertIsNotNone(identity)
        repackaged = copy.deepcopy(pointer)
        repackaged['current_task'].update(execution_plan_blob='f'*40,
                                         execution_plan_dispatch_commit='1'*40)
        self.assertTrue(ep.ExecutionLedger._effect_bytes_match(path, ep.digest(raw.decode()), identity,
                         json.dumps(repackaged).encode(), {}))
        repackaged['current_task']['scope_paths'] = 'MODEL/**'
        self.assertFalse(ep.ExecutionLedger._effect_bytes_match(path, ep.digest(raw.decode()), identity,
                          json.dumps(repackaged).encode(), {}))
        self.assertIsNone(ep.ExecutionLedger._task_pointer_identity('MODEL/OTHER.json', raw))


class FrozenBlockedArchiveRecoveryTests(unittest.TestCase):
    """A foreign pause is historical evidence, never a current PASS or output grant."""
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '--initial-branch=main')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('config', 'user.name', 'frozen pause fixture')
        self.git('config', 'core.autocrlf', 'false')
        current = unit('READ_ARCHIVE')
        self.owner = 'RESULTS/PAUSED-FIXTURE.json'
        self.future = 'RESULTS/PAUSED-FIXTURE/unaccepted.json'
        current['reads'] = [self.owner]
        from tests.test_execution_planner import compile_units
        self.plan = compile_units([current])
        for path in set(self.plan['skills']) | {p for c in self.plan['checks'] for p in c['sources']}:
            self.save(path, (ROOT/path).read_bytes())
        self.save('CENTRAL/CODEX_INPUT.md', b'paused fixture intent\n')
        self.git('add', '.'); self.git('commit', '-m', 'fixture seed')
        seed = self.git('rev-parse', 'HEAD')
        old_md = {**metadata(), 'task_id': 'PAUSED-FIXTURE', 'dispatch_base_commit': seed,
                  'input_blob': self.git('rev-parse', 'HEAD:CENTRAL/CODEX_INPUT.md')}
        old_unit = unit('UNFINISHED', mutation=self.future)
        old = ep.compile_plan(ROOT, old_md, intent(),
            {'reads': [], 'validations': [], 'mutations': [self.future], 'artifacts': []}, units=[old_unit])
        lock_state = ('status: READY\ntask_id: PAUSED-FIXTURE\n'
            'running_input_blob: '+old_md['input_blob']+'\nrunning_main_base: '+seed+'\n'
            'executor_thread_id: '+old_md['executor_thread_id']+'\n')
        self.save('CENTRAL/CODEX_JOB_STATE.md', lock_state.encode())
        self.git('add', '.'); self.git('commit', '-m', 'fixture ready')
        self.save('CENTRAL/CODEX_JOB_STATE.md', lock_state.replace('status: READY', 'status: RUNNING').encode())
        self.git('add', '.'); self.git('commit', '-m', 'fixture original lock')
        original_lock = self.git('rev-parse', 'HEAD')
        path = 'TEMPORARY/PAUSED-FIXTURE/execution-plan.json'
        self.save(path, json.dumps(old).encode())
        blob = self.git('hash-object', path)
        self.save('CENTRAL/CODEX_JOB_STATE.md', ('status: RUNNING\ntask_id: PAUSED-FIXTURE\n'
            'running_input_blob: '+old_md['input_blob']+'\nrunning_main_base: '+seed+'\n'
            'executor_thread_id: '+old_md['executor_thread_id']+'\n'
            'execution_plan_path: '+path+'\nexecution_plan_blob: '+blob+'\n'
            'execution_plan_version: '+str(old['version'])+'\nexecution_plan_sha256: '+old['plan_sha256']+'\n').encode())
        self.git('add', '.'); self.git('commit', '-m', 'publish frozen fixture plan')
        pub = self.git('rev-parse', 'HEAD')
        self.archive = {'task_id': old_md['task_id'], 'status': 'BLOCKED',
            'authorized_input_blob': old_md['input_blob'], 'base_commit': seed,
            'original_lock_commit': original_lock, 'executor_thread_id': old_md['executor_thread_id'],
            'unfinished_plan_units': ['UNFINISHED'], 'job45_complete': False, 'execution_plan': old,
            'execution_plan_role': {'role': 'TERMINAL_CANONICAL_LEDGER', 'active_authority': True,
                                    'source_blob': blob, 'publication_commit': pub}}
        self.archive['final_execution_plan_publication'] = {
            'commit':pub, 'blob':blob, 'version':old['version'], 'sha256':old['plan_sha256']}
        self.archive['historical_control_record'] = {'git_source_bindings': [{
            'commit': pub, 'path': 'CENTRAL/CODEX_INPUT.md', 'git_blob': old_md['input_blob'],
            'hash_mode': 'UTF8_LF', 'sha256': hashlib.sha256(b'paused fixture intent\n').hexdigest()}]}
        self.pointer = {'task_id': old_md['task_id'], 'status': 'BLOCKED', 'current_task': {
            **old_md, 'status': 'BLOCKED', 'dispatch_lock_commit': original_lock,
            'execution_plan_path': path, 'execution_plan_blob': blob,
            'execution_plan_dispatch_commit': pub, 'execution_plan_version': str(old['version']),
            'execution_plan_sha256': old['plan_sha256']}}
        self.commit_archive()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, stderr=subprocess.PIPE).decode().strip()

    def save(self, path, raw):
        file = self.root/path; file.parent.mkdir(parents=True, exist_ok=True); file.write_bytes(raw)

    def commit_archive(self):
        self.save(self.owner, json.dumps(self.archive).encode())
        self.save('CENTRAL/ACTIVE_JOB_CONTRACT.json', json.dumps(self.pointer).encode())
        self.git('add', '.'); self.git('commit', '--allow-empty', '-m', 'sealed historical pause')
        self.plan['binding']['base_commit'] = self.git('rev-parse', 'HEAD'); ep._seal(self.plan)

    def dependencies(self):
        entries = {}
        for row in subprocess.check_output(['git', 'ls-files', '-s', '-z'], cwd=self.root).split(b'\0'):
            if row:
                info, path = row.split(b'\t', 1); mode, blob, _ = info.decode().split()
                entries[path.decode()] = (mode, blob)
        return ep.committed_dependency_paths(self.root, self.plan,
            {'task_id': self.plan['binding']['task_id']}, entries, self.plan['skills'])

    def test_exact_foreign_blocked_archive_preserves_the_unfinished_effect(self):
        before = copy.deepcopy(self.archive)
        paths = self.dependencies()
        self.assertIn(self.owner, paths)
        self.assertNotIn(self.future, paths)
        self.assertFalse((self.root/self.future).exists())
        self.assertEqual(before, self.archive)

    def test_explicit_current_missing_source_is_not_excused_by_the_archive(self):
        self.plan['units'][0]['reads'].append(self.future)
        self.plan['units_by_id']['READ_ARCHIVE']['reads'] = self.plan['units'][0]['reads']
        ep._seal(self.plan)
        with self.assertRaisesRegex(ep.PlanError, 'missing exact tracked owner'):
            self.dependencies()

    def test_changed_owner_is_not_a_preserved_archive(self):
        self.save(self.owner, json.dumps({**self.archive, 'extra': 'changed after task base'}).encode())
        self.git('add', '.'); self.git('commit', '-m', 'changed old owner')
        with self.assertRaisesRegex(ep.PlanError, 'not preserved'):
            self.dependencies()

    def test_missing_terminal_certificate_and_changed_plan_fail_closed(self):
        original = copy.deepcopy(self.archive)
        for mutate in (lambda: self.archive.pop('final_execution_plan_publication'),
                       lambda: self.archive.update(unfinished_plan_units=[]),
                       lambda: self.archive['execution_plan_role'].update(source_blob='a'*40)):
            self.archive = copy.deepcopy(original)
            self.pointer['status'] = 'BLOCKED'
            mutate(); self.commit_archive()
            with self.subTest(archive=self.archive['unfinished_plan_units']), self.assertRaises(ep.PlanError):
                self.dependencies()


if __name__ == '__main__':
    unittest.main()
