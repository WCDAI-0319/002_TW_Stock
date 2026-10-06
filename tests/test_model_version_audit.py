import json
import copy
import hashlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from tools.model_lifecycle_audit import (
    MARKER, audit_lifecycle, audit_terminal_lifecycle, terminal_scope,
    latest_chains,
)


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'tools' / 'model_version_audit.py'


class ModelVersionAuditTests(unittest.TestCase):
    def test_exact_user_pause_baseline_projection_is_bound_and_unfinished(self):
        row={'event_id':'FIXTURE::JOB4_EXACT_W14_BASELINE_ADOPTED','candidate_id':'EXISTING',
             'approved':True,'decision_evidence':{'path':'RESULTS/decision.json','sha256':'a'*64}}
        pointer={'schema_version':3,'task_id':'FIXTURE','status':'BLOCKED','mainline_job':'JOB4_5',
            'base_commit':'b'*40,'terminal_manifest':'RESULTS/FIXTURE.json',
            'current_task':{'task_id':'FIXTURE','status':'BLOCKED','mainline_job':'JOB4_5',
                'dispatch_base_commit':'b'*40,'input_blob':'c'*40,'research_baseline_authorizations':[row]}}
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch);(root/'RESULTS').mkdir()
            (root/pointer['terminal_manifest']).write_text(json.dumps({'task_id':'FIXTURE',
                'user_pause_blocked':{'lineage_projection_repair':{'grant_path':'EXACT'}}}))
            with patch('tools.execution_planner.verify_user_pause_blocked',return_value={'carried_baseline_authorization':row}) as proof:
                scope=terminal_scope(pointer,'FIXTURE',root=root)
                self.assertEqual([row],scope['research_baseline_authorizations']);proof.assert_called_once()
                for edit in ('missing','candidate','event','evidence','foreign'):
                    bad=copy.deepcopy(pointer)
                    if edit=='missing':bad['current_task'].pop('research_baseline_authorizations')
                    elif edit=='foreign':bad['current_task']['task_id']='OTHER'
                    else:bad['current_task']['research_baseline_authorizations'][0][{'candidate':'candidate_id','event':'event_id','evidence':'decision_evidence'}[edit]]='NEW'
                    with self.subTest(edit=edit),self.assertRaises(ValueError):terminal_scope(bad,'FIXTURE',root=root)
                complete=copy.deepcopy(pointer);complete['status']=complete['current_task']['status']='COMPLETE'
                self.assertNotIn('research_baseline_authorizations',terminal_scope(complete,'FIXTURE',root=root))

    def run_audit(self, repo, mode):
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--repo', str(repo), '--mode', mode],
            text=True, capture_output=True, check=False,
        )

    def test_current_cutover_state_is_explicitly_composed(self):
        result = self.run_audit(ROOT, 'governance')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('CUTOVER', result.stdout)

    def test_frozen_exit_snapshot_is_complete_and_preserves_proxy_limitation(self):
        snapshot = json.loads((ROOT / 'MODEL/modules/Exit/V2/MODULE_VERSION.json').read_text(encoding='utf-8'))
        self.assertEqual('Exit', snapshot['module'])
        self.assertEqual('V2', snapshot['version'])
        self.assertEqual({'Monster50', 'Rapid20'}, set(snapshot['lanes']))
        self.assertEqual([], snapshot['candidates'])
        self.assertEqual('PIT_PROXY_RESEARCH_ONLY', snapshot['freeze']['research_pit_limitation'])
        self.assertEqual({'M50_HOLD_EXIT_STATE'}, set(snapshot['reference_dependencies']['Monster50']))
        self.assertEqual({'R20_D46_EXIT'}, set(snapshot['reference_dependencies']['Rapid20']))

    def test_cutover_mode_accepts_complete_composition(self):
        result = self.run_audit(ROOT, 'cutover')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('CUTOVER', result.stdout)

    def test_missing_composition_is_not_treated_as_cutover(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text('# Latest Model\n', encoding='utf-8')
            result = self.run_audit(repo, 'governance')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('MISSING_COMPOSITION_STATE', result.stdout)

    def test_missing_architecture_topology_fails_closed(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root); (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: MIGRATION_GATE_ACTIVE -->\n', encoding='utf-8')
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text('Architecture Version: `TEST`\n', encoding='utf-8')
            result = self.run_audit(repo, 'governance')
        self.assertEqual(result.returncode, 2)
        self.assertIn('MISSING_ARCHITECTURE_TOPOLOGY', result.stdout)

    def test_dangling_latest_version_fails_cutover(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text(
                'Architecture Version: `TEST`\n<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"]} -->\n', encoding='utf-8')
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n<!-- ARCHITECTURE_VERSION: TEST -->\n'
                '| Module | Latest Version |\n| --- | --- |\n'
                '| Select | `MODEL/modules/Select/V1/MODULE_VERSION.json` |\n',
                encoding='utf-8',
            )
            result = self.run_audit(repo, 'cutover')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('DANGLING_VERSION', result.stdout)

    def test_functional_module_rejects_monster50_top_level_row(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root); (repo / 'MODEL').mkdir()
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text(
                'Architecture Version: `TEST`\n<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"]} -->\n', encoding='utf-8')
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n<!-- ARCHITECTURE_VERSION: TEST -->\n| Module | Latest Version |\n| --- | --- |\n'
                '| Monster50 | `MODEL/modules/Monster50/V1/MODULE_VERSION.json` |\n', encoding='utf-8')
            result = self.run_audit(repo, 'cutover')
        self.assertEqual(result.returncode, 2)
        self.assertIn('INVALID_FUNCTIONAL_MODULE:Monster50', result.stdout)

    def test_snapshot_requires_dependency_declaration_for_every_required_lane(self):
        with tempfile.TemporaryDirectory() as root:
            repo = Path(root)
            (repo / 'MODEL' / 'modules' / 'Select' / 'V1').mkdir(parents=True)
            (repo / 'DATA').mkdir()
            (repo / 'MODEL' / 'ARCHITECTURE.md').write_text(
                'Architecture Version: `TEST`\n'
                '<!-- FUNCTIONAL_MODULE_LANES: {"Select":["Monster50","Rapid20"]} -->\n',
                encoding='utf-8',
            )
            (repo / 'MODEL' / 'LATEST_MODEL.md').write_text(
                '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n'
                '<!-- ARCHITECTURE_VERSION: TEST -->\n'
                '| Module | Latest Version |\n| --- | --- |\n'
                '| Select | `MODEL/modules/Select/V1/MODULE_VERSION.json` |\n',
                encoding='utf-8',
            )
            (repo / 'DATA' / 'PROJECT_DATA_DEPENDENCY_MANIFEST.csv').write_text(
                'dependency_id,role,consumer_scopes\n', encoding='utf-8')
            snapshot = {
                'schema': 'MODULE_VERSION_V1', 'module': 'Select', 'version': 'V1',
                'architecture_version': 'TEST',
                'lanes': {'Monster50': {'state': 'x'}, 'Rapid20': {'state': 'x'}},
                'freeze': {'status': 'x'}, 'candidates': [],
                'reference_dependencies': {'Monster50': []},
                'validation': {'transaction_id': 'T', 'reference_completeness': 'PASS', 'status': 'PASS'},
            }
            (repo / 'MODEL' / 'modules' / 'Select' / 'V1' / 'MODULE_VERSION.json').write_text(
                json.dumps(snapshot), encoding='utf-8')
            result = self.run_audit(repo, 'cutover')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('REFERENCE_DEPENDENCY_LANES_MISMATCH:Select', result.stdout)


class HistoricalDispositionReferenceTests(unittest.TestCase):
    """Synthetic complete histories exercise the exact approved twelve-event case."""
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup);self.root=Path(self.temporary.name)
        self.task='JOB4-CAPITAL-ROTATION-REOPEN-20261002'
        seeds=('BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1','BOOK_I20_R1_BROAD_HURDLE_ONLY_V1')
        bands=('FULL_B10_V2','HYBRID_B10_V2','FULL_B25_V2','HYBRID_B25_V2','HYBRID_M65_B25_V2','HYBRID_M70_I_B25_V2')
        self.suffixes=[s+'::'+b for s in seeds for b in bands]
        self.cids=['JOB4_ROUTING_CELL::'+s for s in self.suffixes]
        self.forms=[self.task+'::W13_ROUTING_CELL_FORMED::'+s for s in self.suffixes]
        self.dispositions=[self.task+'::W13_NOMINAL_BAND_G_REJECTED::'+s for s in self.suffixes]
        self.owner='MODEL/modules/Portfolio_Execution/V33/MODULE_VERSION.json';self.definition_owner='MODEL/modules/Portfolio_Execution/V32/MODULE_VERSION.json'
        self.txpath='RESULTS/'+self.task+'/w13-feasible-band-model-transaction.json'
        self.formpath='RESULTS/'+self.task+'/w13-main-routing-model-transaction.json'
        self.failurepath='RESULTS/'+self.task+'/w13-main-routing-comparison.json'
        self.snapshots={};formation_bindings=[];disposition_bindings=[];latest=[]
        modules=[('Select','Select',11),('Entry','Entry',14),('Exit','Exit',19),('Allocation / M','Allocation_M',28),('Sizing','Sizing',17),('Portfolio / Execution','Portfolio_Execution',32)]
        for module,folder,formed_version in modules:
            previous=None
            for version in range(2,formed_version+2):
                path='MODEL/modules/'+folder+'/V'+str(version)+'/MODULE_VERSION.json'
                obj=dict(schema='MODULE_VERSION_V1',module=module,version='V'+str(version),architecture_version='TEST',
                    lanes={'Core':{'state':'FROZEN'}},freeze={'identity':'PRESERVED'},candidates=[],reference_dependencies={'Core':[]},
                    validation=dict(transaction_id='HISTORIC',status='PASS',reference_completeness='PASS'))
                if previous:obj['previous_version']=previous
                if version>=formed_version:
                    rejected=version==formed_version+1
                    for cid in self.cids:
                        candidate=dict(candidate_id=cid,lifecycle='CANDIDATE',disposition='FAIL_CLOSED_AGGREGATE_G_BAND_CONFLICT__ORIGINAL_DEFINITION_RETAINED__NOT_ADOPTED' if rejected else 'COMPONENT_VALIDATED__FULL_ROUTING_REPLAY_PENDING__NOT_ADOPTED',
                            evidence=self.failurepath if rejected else self.formpath,uses_2026_outcomes=False,freeze_authorized=False)
                        if folder=='Portfolio_Execution':candidate.update(definition={'size':0.5,'risk':{'guard':'G'}},ownership='PRIMARY_CANONICAL_DEFINITION')
                        else:candidate.update(canonical_candidate_snapshot=self.definition_owner,ownership='DOWNSTREAM_CANONICAL_REFERENCE')
                        obj['candidates'].append(candidate)
                    obj['validation'].update(task_id=self.task,event_ids=self.dispositions if rejected else self.forms,
                        transaction_id=self.task+('::W13_FEASIBLE_BAND_FORMATION' if rejected else '::W13_MAIN_ROUTING_FORMATION'),
                        evidence=self.txpath if rejected else self.formpath)
                    if rejected:obj['validation']['kind']='JOB4_DISTINCT_G_FEASIBLE_BAND_AND_ORIGINAL_DISPOSITIONS'
                self.write_json(path,obj);self.snapshots[path]=obj;previous=path
                if version==formed_version:formation_bindings.append({'module':module,**self.binding(path)})
                if version==formed_version+1:disposition_bindings.append({'module':module,**self.binding(path)})
            latest.append('| '+module+' | `'+previous+'` |')
        self.write('MODEL/LATEST_MODEL.md','\n'.join(latest));self.write('RESULTS/report.md','Task: '+self.task+'\nStatus: COMPLETE\n')
        self.write_json(self.failurepath,{'diagnostic':'unchanged original G guard rejection'})
        self.transaction=dict(task_id=self.task,input_blob='a'*40,base_commit='b'*40,transaction_id=self.task+'::W13_FEASIBLE_BAND_FORMATION',
            primary_owner=self.owner,requires_model_version=True,candidate_disposition_change_count=12,snapshots=disposition_bindings,records=[])
        for eid,cid,suffix in zip(self.dispositions,self.cids,self.suffixes):
            self.transaction['records'].append(dict(event_id=eid,event_type='CANDIDATE_DISPOSITION_CHANGED',candidate_id=cid,
                source_identity=suffix+'::G_GUARD_REJECTED',requires_model_version=True,
                disposition='FAIL_CLOSED_AGGREGATE_G_BAND_CONFLICT__ORIGINAL_DEFINITION_RETAINED__NOT_ADOPTED',failure_reference=self.failurepath))
        formed=[dict(event_id=eid,event_type='CANDIDATE_FORMED',candidate_id=cid,source_identity=suffix,requires_model_version=True)
                for eid,cid,suffix in zip(self.forms,self.cids,self.suffixes)]
        self.write_json(self.formpath,{'records':formed});self.write_json(self.txpath,self.transaction)
        events=[dict(event_id=row['event_id'],event_type=row['event_type'],candidate_id=row['candidate_id'],
            transaction_id=self.task+('::W13_MAIN_ROUTING_FORMATION' if row['event_type']=='CANDIDATE_FORMED' else '::W13_FEASIBLE_BAND_FORMATION'),
            snapshots=copy.deepcopy(formation_bindings if row['event_type']=='CANDIDATE_FORMED' else disposition_bindings)) for row in formed+self.transaction['records']]
        self.scope=dict(task_id=self.task,mainline_job='JOB4',status='COMPLETE',terminal_evidence='RESULTS/report.md',model_lifecycle_evidence=[self.formpath,self.txpath])
        inventory=[dict(**self.binding(p),format='json',records_pointer='/records',identity_key='source_identity',materiality_key='requires_model_version') for p in (self.formpath,self.txpath)]
        declarations=[dict(source_path=p,source_identity=row['source_identity'],classification='MATERIAL_CANDIDATE',event_id=row['event_id'])
            for p,rows in ((self.formpath,formed),(self.txpath,self.transaction['records'])) for row in rows]
        self.manifest={**self.scope,'input_blob':'a'*40,'authorized_input_blob':'a'*40,'base_commit':'b'*40,
            'model_lifecycle':dict(schema_version=1,disposition='MODEL_EVENTS_REGISTERED',evidence_inventory=inventory,source_dispositions=declarations,events=events,no_candidate_assertion=None)}
        self.refresh_coverage()

    def write(self,relative,text):
        path=self.root/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf8')
    def write_json(self,relative,obj):self.write(relative,json.dumps(obj))
    def binding(self,relative):
        raw=(self.root/relative).read_bytes().replace(b'\r\n',b'\n');return dict(path=relative,hash_mode='UTF8_LF',sha256=hashlib.sha256(raw).hexdigest())
    def refresh_coverage(self):ReverseModelCompletenessTests.refresh_coverage(self)
    def errors(self):return audit_terminal_lifecycle(self.root,self.manifest,self.scope)
    def refresh_snapshot(self,path):
        self.write_json(path,self.snapshots[path])
        for event in self.manifest['model_lifecycle']['events']:
            for binding in event['snapshots']:
                if binding['path']==path:binding.update(self.binding(path))
        for binding in self.transaction['snapshots']:
            if binding['path']==path:binding.update(self.binding(path))
        self.refresh_transaction()
    def refresh_transaction(self):
        self.write_json(self.txpath,self.transaction)
        for binding in self.manifest['model_lifecycle']['evidence_inventory']:
            if binding['path']==self.txpath:binding.update(self.binding(self.txpath))

    def test_exact_twelve_dispositions_keep_immutable_definition_references(self):self.assertEqual([],self.errors())
    def test_changed_numeric_definition_rejects_even_with_refreshed_hashes(self):
        self.snapshots[self.owner]['candidates'][0]['definition']['size']=0.9;self.refresh_snapshot(self.owner);self.assertTrue(self.errors())
    def test_missing_or_altered_transaction_proof_rejects(self):
        self.transaction['records'][0]['candidate_id']='FOREIGN';self.refresh_transaction();self.assertTrue(self.errors())
    def test_foreign_definition_reference_rejects(self):
        path='MODEL/modules/Select/V12/MODULE_VERSION.json';self.snapshots[path]['candidates'][0]['canonical_candidate_snapshot']='MODEL/modules/Portfolio_Execution/V31/MODULE_VERSION.json';self.refresh_snapshot(path);self.assertTrue(self.errors())
    def test_immutable_definition_hash_drift_rejects(self):
        self.snapshots[self.definition_owner]['candidates'][0]['definition']['size']=0.8;self.write_json(self.definition_owner,self.snapshots[self.definition_owner]);self.assertTrue(self.errors())
    def test_missing_sequential_lineage_rejects(self):
        self.snapshots[self.owner]['previous_version']='MODEL/modules/Portfolio_Execution/V31/MODULE_VERSION.json';self.refresh_snapshot(self.owner);self.assertTrue(self.errors())
    def test_unrelated_owner_mismatch_and_unrecognized_extra_event_reject(self):
        event=self.manifest['model_lifecycle']['events'][-1];event['event_id']+='::EXTRA';self.assertTrue(self.errors())
    def test_extra_event_with_consistent_refreshed_coverage_still_rejects(self):
        block=self.manifest['model_lifecycle'];event=block['events'][-1];old=event['event_id'];new=old+'::EXTRA';event['event_id']=new
        for row in self.transaction['records']:
            if row['event_id']==old:row['event_id']=new
        for row in block['source_dispositions']:
            if row.get('event_id')==old:row['event_id']=new
        for binding in event['snapshots']:
            path=binding['path'];obj=self.snapshots[path];obj['validation']['event_ids']=[new if x==old else x for x in obj['validation']['event_ids']];self.refresh_snapshot(path)
        self.refresh_transaction();self.refresh_coverage()
        self.assertTrue(any('HISTORICAL_DISPOSITION_EVENT_SET_INVALID' in x for x in self.errors()),self.errors())
    def test_foreign_disposition_owner_in_transaction_rejects(self):
        self.transaction['primary_owner']='MODEL/modules/Entry/V15/MODULE_VERSION.json';self.refresh_transaction()
        self.assertTrue(any('HISTORICAL_TRANSACTION_PROOF_INVALID' in x for x in self.errors()),self.errors())
    def test_missing_original_definition_hash_binding_rejects(self):
        event=self.manifest['model_lifecycle']['events'][0];event['snapshots']=[b for b in event['snapshots'] if b['path']!=self.definition_owner]
        self.assertTrue(any('HISTORICAL_OWNER_HASH_PROOF_MISSING' in x for x in self.errors()),self.errors())


class ReverseModelCompletenessTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.write('RESULTS/report.md', 'Task: TASK\nStatus: COMPLETE\n')
        self.write('DATA/candidates.csv', 'candidate_id,cost,requires_model_version\nA,10,true\nA,25,true\nD,10,false\n')
        self.v2 = 'MODEL/modules/Sizing/V2/MODULE_VERSION.json'
        self.v3 = 'MODEL/modules/Sizing/V3/MODULE_VERSION.json'
        prior = {'schema': 'MODULE_VERSION_V1', 'module': 'Sizing', 'version': 'V2',
                 'architecture_version': 'TEST', 'lanes': {'Core': {'state': 'FROZEN'}},
                 'freeze': {'identity': 'PRESERVED'}, 'candidates': [],
                 'reference_dependencies': {'Core': []},
                 'validation': {'transaction_id': 'OLD', 'status': 'PASS', 'reference_completeness': 'PASS'}}
        self.write_json(self.v2, prior)
        self.current = copy.deepcopy(prior)
        self.current.update(version='V3', previous_version=self.v2,
                            candidates=[{'candidate_id': 'A', 'definition': {'size': 0.5}, 'freeze_status': 'NOT_FROZEN'}])
        self.current['validation'].update(transaction_id='TRANSACTION', task_id='TASK', event_ids=['EVENT'])
        self.write_json(self.v3, self.current)
        self.latest(self.v3)
        self.scope = {'task_id': 'TASK', 'mainline_job': 'JOB4_5', 'status': 'COMPLETE',
                      'terminal_evidence': 'RESULTS/report.md', 'terminal_manifest': 'DATA/terminal_manifest.json',
                      'model_lifecycle_evidence': ['DATA/candidates.csv']}
        self.manifest = {**self.scope, 'model_lifecycle': {
            'schema_version': 1, 'disposition': 'MODEL_EVENTS_REGISTERED',
            'evidence_inventory': [{**self.binding('DATA/candidates.csv'), 'format': 'csv', 'identity_column': 'candidate_id', 'materiality_key': 'requires_model_version'}],
            'source_dispositions': [
                {'source_path': 'DATA/candidates.csv', 'source_identity': 'A', 'classification': 'MATERIAL_CANDIDATE', 'event_id': 'EVENT'},
                {'source_path': 'DATA/candidates.csv', 'source_identity': 'D', 'classification': 'DIAGNOSTIC_ONLY', 'reason': 'Nonretained ablation'}],
            'events': [{'event_id': 'EVENT', 'candidate_id': 'A', 'event_type': 'CANDIDATE_FORMED',
                        'transaction_id': 'TRANSACTION', 'snapshots': [{'module': 'Sizing', **self.binding(self.v3)}]}],
            'no_candidate_assertion': None}}
        self.refresh_coverage()

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def write_json(self, relative, obj):
        self.write(relative, json.dumps(obj))

    def binding(self, relative):
        raw = (self.root / relative).read_bytes().replace(b'\r\n', b'\n')
        return {'path': relative, 'sha256': hashlib.sha256(raw).hexdigest(), 'hash_mode': 'UTF8_LF'}

    def latest(self, relative):
        self.write('MODEL/LATEST_MODEL.md', '| Sizing | `' + relative + '` |\n')

    def errors(self):
        return audit_terminal_lifecycle(self.root, self.manifest, self.scope)

    def assert_issue(self, expected):
        self.assertTrue(any(expected in x for x in self.errors()), self.errors())

    def refresh_coverage(self):
        """Create independent expected-source facts for a legitimate fixture state."""
        path = 'DATA/formation_coverage.json'
        block = self.manifest['model_lifecycle']
        block['evidence_inventory'] = [b for b in block['evidence_inventory'] if b.get('path') != path]
        block['source_dispositions'] = [r for r in block['source_dispositions'] if r['source_path'] != path]
        self.scope['model_lifecycle_evidence'] = [p for p in self.scope['model_lifecycle_evidence'] if p != path]
        types = {e['event_id']: e['event_type'] for e in block['events']}
        rows = []
        for index, disposition in enumerate(block['source_dispositions']):
            eid = disposition.get('event_id')
            rows.append({'coverage_id': 'C' + str(index), 'source_path': disposition['source_path'],
                         'source_identity': disposition['source_identity'], 'requires_model_version': eid is not None,
                         'expected_classification': disposition['classification'], 'expected_event_id': eid,
                         'expected_event_type': types.get(eid)})
        self.write_json(path, {'rows': rows})
        self.scope['model_lifecycle_evidence'].append(path)
        block['evidence_inventory'].append({**self.binding(path), 'format': 'json', 'records_pointer': '/rows',
                                           'identity_key': 'coverage_id', 'materiality_key': 'requires_model_version',
                                           'role': 'FORMATION_COVERAGE'})
        for row in rows:
            declaration = {'source_path': path, 'source_identity': row['coverage_id'],
                           'classification': row['expected_classification']}
            if row['expected_event_id'] is not None:
                declaration['event_id'] = row['expected_event_id']
            else:
                declaration['reason'] = 'Checked original source classification'
            block['source_dispositions'].append(declaration)

    def no_event(self):
        block = self.manifest['model_lifecycle']
        self.write('DATA/candidates.csv', 'candidate_id,cost,requires_model_version\nA,10,false\nD,10,false\n')
        block['evidence_inventory'][0].update(self.binding('DATA/candidates.csv'))
        block.update(disposition='NO_MODEL_EVENT', events=[], no_candidate_assertion={
            'reason': 'Evidence review only', 'formation_count': 0, 'baseline_change_count': 0,
            'candidate_definition_change_count': 0})
        for row in block['source_dispositions']:
            row.update(classification='REUSED_UNCHANGED', reason='Existing evidence only')
            row.pop('event_id', None)
        self.latest(self.v2)
        (self.root / self.v3).unlink()
        self.refresh_coverage()

    def install_authority(self):
        self.write('CENTRAL/WORKSPACE_POLICY.md', MARKER)
        self.write_json('CENTRAL/ACTIVE_JOB_CONTRACT.json', {
            'task_id': 'OLD_RESEARCH', 'mainline_job': 'JOB4_5', 'status': 'COMPLETE',
            'terminal_manifest': 'DATA/old_manifest.json', 'governance_reopen': self.scope})
        self.write_json('CENTRAL/MAINLINE_AUTHORIZATION.json', {'last_terminal_task_id': 'TASK'})
        self.write_json(self.scope['terminal_manifest'], self.manifest)

    def git(self, *args):
        result = subprocess.run(['git', *args], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        return result.stdout.strip()

    def test_registered_candidate_passes_and_preserves_freeze(self):
        self.assertEqual([], self.errors())
        self.assertEqual({'identity': 'PRESERVED'}, self.current['freeze'])

    def test_immutable_legacy_v2_identity_fields_and_real_module_names_remain_compatible(self):
        legacy = json.loads((self.root / self.v2).read_text())
        legacy['candidates'] = [{'identity': 'OLD_DIAGNOSTIC', 'disposition': 'REJECTED'}]
        self.write_json(self.v2, legacy)
        self.current['candidates'].append({'identity': 'OLD_DIAGNOSTIC', 'candidate_id': 'OLD_DIAGNOSTIC', 'disposition': 'REJECTED'})
        self.write_json(self.v3, self.current)
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        before = (self.root / self.v2).read_bytes()
        self.assertEqual([], self.errors())
        self.assertEqual(before, (self.root / self.v2).read_bytes())
        chains = latest_chains(ROOT)
        self.assertIn('G / Market Safety', chains)
        self.assertIn('Portfolio / Execution', chains)

    def test_future_unregistered_candidate_and_omitted_declaration_fail(self):
        self.current['candidates'] = []
        self.write_json(self.v3, self.current)
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        self.assert_issue('CANDIDATE_MISSING_FROM_SNAPSHOT')
        del self.manifest['model_lifecycle']
        self.assert_issue('MISSING_MODEL_LIFECYCLE_DECLARATION')

    def test_source_identity_omission_or_extra_or_duplicate_fails(self):
        original = copy.deepcopy(self.manifest)
        rows = self.manifest['model_lifecycle']['source_dispositions']
        rows.pop()
        self.assert_issue('SOURCE_COVERAGE_MISMATCH')
        self.manifest = copy.deepcopy(original)
        self.manifest['model_lifecycle']['source_dispositions'][1]['source_identity'] = 'INVENTED'
        self.assert_issue('SOURCE_COVERAGE_MISMATCH')
        self.manifest = original
        self.manifest['model_lifecycle']['source_dispositions'].append(copy.deepcopy(original['model_lifecycle']['source_dispositions'][0]))
        self.assert_issue('DUPLICATE_SOURCE_DISPOSITION')

    def test_false_no_candidate_assertion_rejects_material_event(self):
        self.manifest['model_lifecycle']['disposition'] = 'NO_MODEL_EVENT'
        self.assert_issue('FALSE_NO_CANDIDATE_ASSERTION')

    def test_false_diagnostic_label_cannot_hide_evidenced_candidate(self):
        self.manifest['model_lifecycle']['source_dispositions'][0].update(
            classification='DIAGNOSTIC_ONLY', reason='False assertion')
        self.assert_issue('FALSE_SOURCE_DISPOSITION')

    def test_event_type_mutation_is_rejected_by_independent_coverage(self):
        self.manifest['model_lifecycle']['events'][0]['event_type'] = 'BASELINE_CHANGED'
        self.assert_issue('EVENT_TYPE_MISMATCH')

    def test_original_untyped_catalog_cannot_be_downgraded_while_synthetic_event_remains(self):
        block = self.manifest['model_lifecycle']
        block['evidence_inventory'][0].pop('materiality_key')
        original = block['source_dispositions'][0]
        original.update(classification='DIAGNOSTIC_ONLY', reason='False downgrade')
        original.pop('event_id')
        self.assert_issue('SOURCE_EXPECTATION_MISMATCH')

    def test_untyped_catalog_missing_independent_coverage_is_rejected(self):
        block = self.manifest['model_lifecycle']
        block['evidence_inventory'][0].pop('materiality_key')
        coverage = json.loads((self.root / 'DATA/formation_coverage.json').read_text())
        coverage['rows'].pop()
        self.write_json('DATA/formation_coverage.json', coverage)
        block['evidence_inventory'][1].update(self.binding('DATA/formation_coverage.json'))
        block['source_dispositions'].pop()
        self.assert_issue('UNTYPED_SOURCE_COVERAGE_MISSING')

    def baseline_event(self):
        block = self.manifest['model_lifecycle']
        block['events'][0]['event_type'] = 'BASELINE_CHANGED'
        block['source_dispositions'][0]['classification'] = 'BASELINE_CHANGE'
        self.refresh_coverage()
        self.write_json('DATA/baseline_decision.json', {'approved': True, 'candidate_id': 'A'})
        block['events'][0]['baseline_authorization_evidence'] = self.binding('DATA/baseline_decision.json')

    def test_new_baseline_requires_explicit_separate_research_authorization(self):
        self.baseline_event()
        self.assert_issue('NEW_BASELINE_NOT_AUTHORIZED')
        self.scope['research_baseline_authorizations'] = [{
            'event_id': 'EVENT', 'candidate_id': 'A', 'approved': True,
            'decision_evidence': self.binding('DATA/baseline_decision.json')}]
        self.assertEqual([], self.errors())

    def test_historical_baseline_requires_matching_provenance_and_bound_decision(self):
        self.baseline_event()
        self.current['validation']['kind'] = 'HISTORICAL_LIFECYCLE_RECONCILIATION'
        provenance = {'commit': 'a' * 40, 'task_id': 'OLD_TASK', 'effective_job': 'JOB4'}
        self.current['validation']['historical_event'] = provenance
        self.current['candidates'][0]['historical_provenance'] = dict(provenance)
        self.current['candidates'][0]['definition']['source_evidence'] = ['DATA/baseline_decision.json']
        self.write_json(self.v3, self.current)
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        self.assertEqual([], self.errors())
        self.current['candidates'][0]['historical_provenance']['commit'] = 'b' * 40
        self.write_json(self.v3, self.current)
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        self.assert_issue('HISTORICAL_BASELINE_PROVENANCE_MISSING')

    def test_no_event_requires_complete_evidence_and_integer_zero_counts(self):
        self.no_event()
        self.assertEqual([], self.errors())
        self.manifest['model_lifecycle']['source_dispositions'].pop()
        self.assert_issue('SOURCE_COVERAGE_MISMATCH')

    def test_original_catalog_schema_is_immutable_but_typed_formation_evidence_is_required(self):
        original = (self.root / 'DATA/candidates.csv').read_bytes()
        self.write('DATA/legacy.csv', 'candidate_id\nA\nD\n')
        block = self.manifest['model_lifecycle']
        self.scope['model_lifecycle_evidence'].append('DATA/legacy.csv')
        block['evidence_inventory'].append({**self.binding('DATA/legacy.csv'), 'format': 'csv', 'identity_column': 'candidate_id'})
        for row in list(block['source_dispositions'][:2]):
            block['source_dispositions'].append({**row, 'source_path': 'DATA/legacy.csv'})
        self.refresh_coverage()
        self.assertEqual([], self.errors())
        self.assertEqual(original, (self.root / 'DATA/candidates.csv').read_bytes())
        for binding in block['evidence_inventory']:
            binding.pop('materiality_key', None)
        self.assert_issue('TYPED_FORMATION_EVIDENCE_MISSING')

    def test_snapshot_added_candidate_cannot_hide_behind_another_declared_event(self):
        self.current['candidates'].append({'candidate_id': 'UNDECLARED', 'definition': {'size': 0.7}})
        self.write_json(self.v3, self.current)
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        self.assert_issue('UNDECLARED_SNAPSHOT_CANDIDATE_DELTA')

    def test_lying_no_event_cannot_hide_task_snapshot_or_new_material_source(self):
        saved = copy.deepcopy(self.current)
        self.no_event()
        self.write_json(self.v3, saved)
        self.assert_issue('TASK_SNAPSHOT_NOT_IN_LATEST_LINEAGE')

    def test_evidence_hash_contract_inventory_and_transaction_fail_closed(self):
        original = copy.deepcopy(self.manifest)
        self.manifest['model_lifecycle']['evidence_inventory'][0]['sha256'] = '0' * 64
        self.assert_issue('EVIDENCE_HASH_MISMATCH')
        self.manifest = copy.deepcopy(original)
        self.scope['model_lifecycle_evidence'].append('DATA/omitted.csv')
        self.assert_issue('EVIDENCE_INVENTORY_MISMATCH')
        self.scope['model_lifecycle_evidence'].pop()
        self.manifest['model_lifecycle']['events'][0]['transaction_id'] = 'WRONG'
        self.assert_issue('TRANSACTION_MISMATCH')

    def test_older_event_reachable_from_latest_successor_passes(self):
        successor = copy.deepcopy(self.current)
        successor.update(version='V4', previous_version=self.v3)
        successor['validation'].update(task_id='LATER', transaction_id='LATER', event_ids=['LATER'])
        path = 'MODEL/modules/Sizing/V4/MODULE_VERSION.json'
        self.write_json(path, successor)
        self.latest(path)
        self.assertEqual([], self.errors())

    def test_stale_latest_and_missing_predecessor_fail(self):
        self.latest(self.v2)
        self.assert_issue('TASK_SNAPSHOT_NOT_IN_LATEST_LINEAGE')
        self.latest(self.v3)
        self.current.pop('previous_version')
        self.write_json(self.v3, self.current)
        self.assert_issue('PREDECESSOR_MISSING')

    def test_primary_owner_reference_cross_module_passes_and_missing_module_fails(self):
        prior = json.loads((self.root / self.v2).read_text())
        prior['module'] = 'Portfolio / Execution'
        p2 = 'MODEL/modules/Portfolio_Execution/V2/MODULE_VERSION.json'
        p3 = 'MODEL/modules/Portfolio_Execution/V3/MODULE_VERSION.json'
        self.write_json(p2, prior)
        downstream = copy.deepcopy(self.current)
        downstream.update(module='Portfolio / Execution', previous_version=p2,
                          candidates=[{'candidate_id': 'A', 'canonical_candidate_snapshot': self.v3}])
        self.write_json(p3, downstream)
        self.write('MODEL/LATEST_MODEL.md', f'| Sizing | `{self.v3}` |\n| Portfolio / Execution | `{p3}` |\n')
        bindings = self.manifest['model_lifecycle']['events'][0]['snapshots']
        bindings.append({'module': 'Portfolio / Execution', **self.binding(p3)})
        self.assertEqual([], self.errors())
        bindings.pop()
        self.assert_issue('UNDECLARED_SNAPSHOT_CANDIDATE_DELTA')

    def test_bad_owner_reference_and_unauthorized_freeze_change_fail(self):
        self.current['candidates'][0]['canonical_candidate_snapshot'] = self.v2
        self.write_json(self.v3, self.current)
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        self.assert_issue('CANDIDATE_OWNER_AMBIGUOUS')
        self.current['candidates'][0].pop('canonical_candidate_snapshot')
        self.current['freeze']['identity'] = 'UNAUTHORIZED'
        self.write_json(self.v3, self.current)
        self.write_json('CENTRAL/MAINLINE_AUTHORIZATION.json', {'freeze_authorized': False})
        self.manifest['model_lifecycle']['events'][0]['snapshots'][0].update(self.binding(self.v3))
        self.assert_issue('UNAUTHORIZED_FREEZE_DELTA')

    def test_json_inventory_and_path_escape_are_checked(self):
        self.write_json('DATA/observations.json', {'rows': [{'id': 'A', 'formed': True}, {'id': 'D', 'formed': False}]})
        self.scope['model_lifecycle_evidence'] = ['DATA/observations.json']
        block = self.manifest['model_lifecycle']
        block['evidence_inventory'] = [{**self.binding('DATA/observations.json'), 'format': 'json', 'records_pointer': '/rows', 'identity_key': 'id', 'materiality_key': 'formed'}]
        block['source_dispositions'] = block['source_dispositions'][:2]
        for row in block['source_dispositions']:
            row['source_path'] = 'DATA/observations.json'
        self.refresh_coverage()
        self.assertEqual([], self.errors())
        block['evidence_inventory'][0]['path'] = '../outside.json'
        self.scope['model_lifecycle_evidence'][0] = '../outside.json'
        self.assert_issue('EVIDENCE_MISSING_OR_OUTSIDE_REPO')

    def test_exact_governance_terminal_scope_not_old_research(self):
        self.install_authority()
        self.assertEqual([], audit_lifecycle(self.root, task_id='TASK', status='COMPLETE', evidence='RESULTS/report.md'))
        self.assertTrue(audit_lifecycle(self.root, task_id='UNKNOWN', status='COMPLETE'))
        self.assertTrue(audit_lifecycle(self.root, task_id='TASK', status='FAILED'))
        scope = terminal_scope({'task_id': 'OLD', 'mainline_job': 'JOB4_5', 'governance_reopen': self.scope}, 'TASK')
        self.assertEqual('TASK', scope['task_id'])

    def test_policy_removal_and_changed_terminal_omission_fail_ci_base(self):
        self.install_authority()
        self.git('init')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('add', '.')
        self.git('commit', '-m', 'activation fixture')
        self.write('CENTRAL/WORKSPACE_POLICY.md', 'Marker removed')
        self.assertIn('LIFECYCLE_POLICY_REMOVED_OR_DOWNGRADED', audit_lifecycle(self.root, base='HEAD'))
        self.write('CENTRAL/WORKSPACE_POLICY.md', MARKER)
        other = copy.deepcopy(self.manifest)
        other['task_id'] = 'OTHER'
        other.pop('model_lifecycle')
        other['model_lifecycle_terminal_scope'] = {**self.scope, 'task_id': 'OTHER'}
        self.write_json('DATA/new/terminal_manifest.json', other)
        self.git('add', 'DATA/new/terminal_manifest.json')
        self.assertIn('MISSING_MODEL_LIFECYCLE_DECLARATION', audit_lifecycle(self.root, base='HEAD'))

    def test_git_base_rejects_untracked_snapshot_task_spoof_and_historical_rewrite(self):
        self.install_authority()
        self.git('init')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('add', '.')
        self.git('commit', '-m', 'known snapshots')
        successor = copy.deepcopy(self.current)
        successor.update(version='V4', previous_version=self.v3)
        successor['validation']['task_id'] = 'FORGED_OTHER_TASK'
        p4 = 'MODEL/modules/Sizing/V4/MODULE_VERSION.json'
        self.write_json(p4, successor)
        self.latest(p4)
        self.assertTrue(any('NEW_SNAPSHOT_TASK_MISMATCH' in error for error in audit_lifecycle(self.root, base='HEAD')))
        successor['validation'].pop('task_id')
        self.write_json(p4, successor)
        self.assertTrue(any('NEW_SNAPSHOT_TASK_MISMATCH' in error for error in audit_lifecycle(self.root, base='HEAD')))
        (self.root / p4).unlink()
        self.latest(self.v3)
        self.current['candidates'][0]['definition']['size'] = 999
        self.write_json(self.v3, self.current)
        self.assertTrue(any('IMMUTABLE_SNAPSHOT_CHANGED' in error for error in audit_lifecycle(self.root, base='HEAD')))


class PausedTerminalCliProjectionTests(unittest.TestCase):
    def test_validation_argv_without_manifest_recovers_exact_canonical_owner(self):
        import importlib
        with patch('sys.path',[str(ROOT/'tools'),*sys.path]):cli=importlib.import_module('tools.model_version_audit')
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch);(root/'CENTRAL').mkdir();(root/'RESULTS').mkdir();(root/'MODEL').mkdir()
            relative='RESULTS/T.json';(root/relative).write_text(json.dumps({'task_id':'T','status':'BLOCKED','user_pause_blocked':{'kind':'USER_PAUSE_BLOCKED'}}))
            pointer={'schema_version':3,'task_id':'T','status':'BLOCKED','terminal_manifest':relative,
                     'current_task':{'task_id':'T','status':'BLOCKED'}}
            (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps(pointer))
            (root/'MODEL/LATEST_MODEL.md').write_text('<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->')
            argv=['model_version_audit.py','--repo',str(root),'--mode','cutover','--task-id','T','--status','BLOCKED','--evidence','RESULTS/T.md']
            with patch('sys.argv',argv),patch.object(cli,'audit',return_value=[]) as audit:
                self.assertEqual(0,cli.main())
            self.assertEqual(relative,audit.call_args.kwargs['manifest_path'])
            for index,value in ((6,'FOREIGN'),(8,'COMPLETE'),(8,'FAILED')):
                bad=list(argv);bad[index]=value
                with self.subTest(value=value),patch('sys.argv',bad),patch.object(cli,'audit',return_value=[]) as audit:
                    self.assertEqual(2,cli.main());audit.assert_not_called()

if __name__ == '__main__':
    unittest.main()
