import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from CODE.research import package_job4_corrective_terminal as package


class PackagingTests(unittest.TestCase):
    def test_missing_or_nonboolean_invariant_and_nonfinite_reconciliation_fail(self):
        good=pd.DataFrame({'candidate_id':['FMB'],'all_open_cap_invariants_pass':[True],'gross_code_pnl_reconciliation_ntd':[0.]})
        package.validate_invariants(good)
        for column,value in [('all_open_cap_invariants_pass',None),('all_open_cap_invariants_pass','True'),
                             ('gross_code_pnl_reconciliation_ntd',float('nan')),('gross_code_pnl_reconciliation_ntd',float('inf'))]:
            bad=good.copy().astype(object);bad.loc[0,column]=value
            with self.assertRaises(ValueError):package.validate_invariants(bad)

    def test_changed_metrics_or_finalist_invalidates_verified_snapshot(self):
        snapshot={'annual.csv':'a'*64,'decision_record.json':'b'*64}
        package.validate_snapshot(snapshot,snapshot)
        for name in snapshot:
            changed={**snapshot,name:'c'*64}
            with self.assertRaises(ValueError):package.validate_snapshot(snapshot,changed)

    def test_finalist_must_belong_to_complete_task_evidence(self):
        valid={'task_id':package.TASK,'finalists':[{'candidate_id':'FMB'}]}
        package.validate_decision(valid,{'FMB'})
        for bad in [{'task_id':'other','finalists':valid['finalists']},
                    {'task_id':package.TASK,'finalists':[]},
                    {'task_id':package.TASK,'finalists':[{'candidate_id':'arbitrary'}]}]:
            with self.assertRaises(ValueError):package.validate_decision(bad,{'FMB'})

    def test_lifecycle_identity_decision_and_capability_are_bound(self):
        good={'task_id':package.TASK,'decision_sha256':'a'*64,'capability_status':'JEV_CAPABILITY_BLOCKED'}
        live={'task_id':package.TASK,'status':'JEV_CAPABILITY_BLOCKED','failure_class':'CREDENTIALS_UNAVAILABLE'}
        package.validate_lifecycle_binding(good,live,'a'*64)
        for bad in [{}, {**good,'task_id':'other'}, {**good,'decision_sha256':'b'*64}, {**good,'capability_status':'AVAILABLE'}]:
            with self.assertRaises(ValueError):package.validate_lifecycle_binding(bad,live,'a'*64)

    def test_dependency_collection_pins_inherited_baseline_and_cost_files(self):
        with patch.object(package,'immutable_source_hashes',return_value={}):
            paths=package.research_dependency_paths()
        inherited=package.inherited_input_paths()
        self.assertTrue(inherited<=paths)
        self.assertEqual(len(inherited),5)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'inherited_cost.csv';path.write_text('1\n')
            before={str(path):package.sha(path)}
            path.write_text('2\n')
            with self.assertRaises(ValueError):package.validate_snapshot(before,{str(path):package.sha(path)})

    def test_missing_pin_and_changed_legacy_source_or_policy_fail(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):package.load_required_pin(Path(temp))
        pin={'scored_frame_sha256':'s','g_frame_sha256':'g','labels_sha256':'l','policy_sha256':'p'}
        sources={'source':'h'}
        record={'status':'RECONSTRUCTED_FRAME_MATCH','source_hashes':sources,'policy_sha256':'p',
                'fingerprint_file_sha256':'pin','frame_hashes':{k:pin[k] for k in ('scored_frame_sha256','g_frame_sha256','labels_sha256')}}
        package.validate_pin_provenance(pin,record,sources,'p','pin',False)
        for bad in [{}, {**record,'source_hashes':{'source':'changed'}},{**record,'policy_sha256':'changed'}]:
            with self.assertRaises(ValueError):package.validate_pin_provenance(pin,bad,sources,'p','pin',False)

    def test_legacy_unused_policy_exception_is_narrow_and_hash_bound(self):
        pin={'scored_frame_sha256':'s','g_frame_sha256':'g','labels_sha256':'l','policy_sha256':'old'}
        sources={'source':'h'}
        for name in ('MIDDLE120__GREEN','SELECT075__GLOBAL'):
            record={'candidate_id':name,'status':'RECONSTRUCTED_FRAME_MATCH','source_hashes':sources,'policy_sha256':'old',
                'reconstructed_policy_sha256':'new','policy_applicability':'UNUSED_BY_SCORE_OR_SELECT_TRANSFORMATION',
                'fingerprint_file_sha256':'pin','frame_hashes':{k:pin[k] for k in ('scored_frame_sha256','g_frame_sha256','labels_sha256')}}
            package.validate_pin_provenance(pin,record,sources,'new','pin',False,name)
            with self.assertRaises(ValueError):package.validate_pin_provenance(pin,{**record,'candidate_id':'PROFIT030__GLOBAL'},sources,'new','pin',False,'PROFIT030__GLOBAL')
            for key,value in [('frame_hashes',{}),('source_hashes',{}),('fingerprint_file_sha256','other'),('reconstructed_policy_sha256','other')]:
                with self.subTest(name=name,key=key):
                    with self.assertRaises(ValueError):package.validate_pin_provenance(pin,{**record,key:value},sources,'new','pin',False,name)
