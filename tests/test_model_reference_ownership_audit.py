import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from model_reference_ownership_audit import (  # noqa: E402
    MANIFEST,
    audit,
    digest,
    forbidden_fields,
    pointer_issues,
    prepare_sparse_recovery,
    validate_successor,
)


import tempfile
import model_reference_ownership_audit as ownership


class ReferenceOwnershipTests(unittest.TestCase):
    def test_sparse_projection_includes_declared_git_data_without_working_copy(self):
        import subprocess,sys,tempfile
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);(root/'MODEL').mkdir();(root/'DATA/derived').mkdir(parents=True)
            def git(*args):return subprocess.check_output(['git',*args],cwd=root)
            git('init','--initial-branch=main');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
            rows=[]
            for i in range(10):
                path=f'MODEL/modules/M{i}/V1/MODULE_VERSION.json';target=root/path;target.parent.mkdir(parents=True)
                target.write_text(json.dumps({'definition':{'source':'DATA/derived/needed.csv#row'},'previous_version':None}))
                rows.append(f'| M{i} | `{path}` |')
            (root/'MODEL/LATEST_MODEL.md').write_text('\n'.join(rows))
            source=root/'DATA/derived/needed.csv';source.write_text('fixture,value\nrow,1\n')
            unrelated=root/'DATA/derived/unrelated.csv';unrelated.write_text('unrelated\n')
            canonical=root/'DATA/derived/canonical.csv';canonical.write_bytes(source.read_bytes())
            git('add','.');source.unlink()
            blob=subprocess.check_output(
                ['git','hash-object','-w','--stdin'],cwd=root,input=b'canonical.csv').decode().strip()
            git('update-index','--cacheinfo','120000',blob,'DATA/derived/needed.csv')
            git('commit','-m','fixture');canonical.unlink()
            result=subprocess.run([sys.executable,str(ROOT/'tools/model_reference_ownership_audit.py'),'--repo',str(root),'--sparse-paths'],capture_output=True,text=True)
            self.assertEqual(0,result.returncode,result.stdout+result.stderr)
            self.assertEqual(['/DATA/derived/canonical.csv','/DATA/derived/needed.csv'],result.stdout.splitlines())
            self.assertFalse(source.exists(),'projection does not itself materialize or mutate data')
            git('config','core.symlinks','true')
            subprocess.run(['git','sparse-checkout','set','--no-cone','--stdin'],cwd=root,
                           input='/*\n!/DATA/\n',text=True,check=True)
            self.assertEqual(['/DATA/derived/canonical.csv','/DATA/derived/needed.csv'],prepare_sparse_recovery(root))
            self.assertTrue(source.is_symlink())
            self.assertEqual(canonical.read_bytes(),source.read_bytes())
            self.assertFalse(unrelated.exists(),'unrelated DATA stays outside the recovery projection')

    def setUp(self):
        self.before_path = "MODEL/modules/Select/V6/MODULE_VERSION.json"
        self.after_path = "MODEL/modules/Select/V7/MODULE_VERSION.json"
        self.before = json.loads((ROOT / self.before_path).read_text(encoding="utf-8"))
        self.after = json.loads((ROOT / self.after_path).read_text(encoding="utf-8"))
        self.manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))

    def test_current_successors_and_lossless_extraction_pass(self):
        self.assertEqual([], audit(ROOT))
        self.assertEqual([], validate_successor(ROOT, self.before, self.after, self.after_path, self.manifest))

    def test_forbidden_reference_detail_fails(self):
        for field in (
            {"git_blob": "a" * 40},
            {"source_hashes": {"raw": "a" * 64}},
            {"provider_url": "https://example.invalid"},
            {"historical_provenance": {"commit": "a" * 40}},
            {"source": "C:/Users/User/private/raw.csv"},
            {"source": "DATA/Download/stale.csv"},
            {"source": "TEMPORARY/stale.csv"},
        ):
            with self.subTest(field=field):
                self.assertTrue(forbidden_fields(field))

    def test_stable_pointer_allowed_but_dangling_pointer_rejected(self):
        valid = {"evidence": "DATA/SOURCE_MANIFEST.md", "implementation_pointers": ["CODE/research/run_job4_corrective_research.py"]}
        self.assertEqual([], forbidden_fields(valid))
        self.assertEqual([], pointer_issues(ROOT, valid))
        self.assertTrue(pointer_issues(ROOT, {"evidence": "DATA/derived/absent-reference.csv"}))

    def test_snapshot_hash_is_stable_across_checkout_line_endings(self):
        self.assertEqual(digest(b'{"a": 1}\n'), digest(b'{"a": 1}\r\n'))

    def test_parameter_or_removed_fragment_tamper_breaks_parity(self):
        changed = copy.deepcopy(self.after)
        changed["candidates"][0]["disposition"] = "ADOPTED"
        self.assertIn("REPRESENTATION_PARITY_MISMATCH:" + self.after_path,
                      validate_successor(ROOT, self.before, changed, self.after_path, self.manifest))
        corrupt = copy.deepcopy(self.manifest)
        corrupt["snapshots"][0]["candidate_entries"][0]["removed"][0]["value"] = "lost"
        self.assertIn("PROVENANCE_EXTRACTION_MISMATCH:" + self.after_path,
                      validate_successor(ROOT, self.before, self.after, self.after_path, corrupt))


class OwnershipSuccessorContinuationTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory()
        self.root=Path(self.temporary.name);self.rows=[];snapshots=[]
        def save(p,data):
            target=self.root/p;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(ownership.encoded(data))
        self.save=save
        for i in range(10):
            module=f'M{i}';before_path=f'MODEL/modules/{module}/V1/MODULE_VERSION.json'
            before={'schema':'MODULE_VERSION_V1','module':module,'version':'V1','architecture_version':'fixture',
                    'freeze':{'identity':'fixture-freeze'},'lanes':{'Core':{}},'reference_dependencies':{'Core':[]},
                    'candidates':[],'validation':{'status':'PASS','reference_completeness':'PASS','transaction_id':'fixture-initial'}}
            save(before_path,before)
            if i<7:
                after,row=ownership.slim_snapshot(self.root,before,before_path)
                save(row['after_snapshot'],after);snapshots.append(row);latest=row['after_snapshot']
            else:latest=before_path
            self.rows.append((module,latest))
        self.manifest={'task_id':ownership.TASK_ID,'canonical_data_authority':ownership.DATA_AUTHORITY,'snapshots':snapshots}
        save(ownership.MANIFEST,self.manifest)
        self.latest()
    def tearDown(self):self.temporary.cleanup()
    def latest(self):
        (self.root/'MODEL/LATEST_MODEL.md').write_text('\n'.join(f'| {m} | `{p}` |' for m,p in self.rows),encoding='utf8')
    def successor(self):
        prior=self.rows[0][1];data=json.loads((self.root/prior).read_text(encoding='utf8'))
        data['version']='V3';data['previous_version']=prior
        data['validation']={'kind':'CANDIDATE_FORMATION','status':'PASS','reference_completeness':'PASS','transaction_id':'fixture-formation'}
        data['candidates'].append({'candidate_id':'fixture-candidate','identity':'fixture','lifecycle':'CANDIDATE'})
        out='MODEL/modules/M0/V3/MODULE_VERSION.json';self.save(out,data)
        self.rows[0]=('M0',out);self.latest()
        return out,data
    def test_functional_successor_retains_valid_migration_ancestry(self):
        self.assertEqual([],ownership.audit(self.root));self.successor()
        self.assertEqual([],audit(self.root))
    def test_unchanged_migration_still_passes(self):self.assertEqual([],audit(self.root))
    def test_severed_or_skipped_predecessor_fails(self):
        out,data=self.successor();data['previous_version']='MODEL/modules/M0/V1/MODULE_VERSION.json';self.save(out,data)
        self.assertTrue(any('PREDECESSOR_MISMATCH' in x for x in audit(self.root)))
    def test_foreign_module_fails(self):
        out,data=self.successor();data['module']='M1';self.save(out,data)
        self.assertTrue(any('MODULE_MISMATCH' in x for x in audit(self.root)))
    def test_ancestor_byte_tamper_fails(self):
        self.successor();anchor='MODEL/modules/M0/V2/MODULE_VERSION.json'
        data=json.loads((self.root/anchor).read_text(encoding='utf8'));data['freeze']['identity']='tampered';self.save(anchor,data)
        self.assertTrue(any('PARITY_MISMATCH' in x or 'HASH_MISMATCH' in x for x in audit(self.root)))
    def test_orphan_manifest_anchor_fails(self):
        self.manifest['snapshots'][0]['module']='Absent';self.save(ownership.MANIFEST,self.manifest)
        self.assertIn('PROVENANCE_MANIFEST_LATEST_SET_MISMATCH',audit(self.root))
    def test_duplicate_manifest_anchor_fails(self):
        self.manifest['snapshots'].append(copy.deepcopy(self.manifest['snapshots'][0]));self.save(ownership.MANIFEST,self.manifest)
        self.assertIn('DUPLICATE_PROVENANCE_SNAPSHOT',audit(self.root))
    def test_forbidden_current_detail_still_fails(self):
        out,data=self.successor();data['candidates'][0]['source_hash']='a'*64;self.save(out,data)
        self.assertTrue(any('FORBIDDEN' in x for x in audit(self.root)))


if __name__ == "__main__":
    unittest.main()
