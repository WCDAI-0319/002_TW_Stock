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


if __name__ == "__main__":
    unittest.main()
