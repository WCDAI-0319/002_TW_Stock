import hashlib
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path


class RelocationValidationTests(unittest.TestCase):
    def fixture(self,root):
        source=root/'repo/HISTORY/backup/aborted'; source.mkdir(parents=True)
        (source/'unique.txt').write_bytes(b'unique immutable bytes')
        (root/'repo/CENTRAL').mkdir(); (root/'repo/CENTRAL/owner.md').write_text('Canonical operational owner')
        inventory=[{'path':'unique.txt','bytes':22,'sha256':hashlib.sha256(b'unique immutable bytes').hexdigest()}]
        destination=root/'preserved/destination'; rollback=root/'preserved/rollback'
        shutil.copytree(source,destination); shutil.copytree(source,rollback)
        row={'row_id':'safe','task_id':'TASK','source':str(source),'source_root':str(root/'repo/HISTORY/backup'),
             'destination':str(destination),'rollback':str(rollback),'external_root':str(root/'preserved'),
             'canonical_owner':'CENTRAL/owner.md','provenance':'KNOWN','unique_evidence':'PRESERVED',
             'source_class':'ABORTED_OR_PRELOCK',
             'reference_owners':['CENTRAL/owner.md'],'inventory':inventory}
        row['reference_inventory']=[{'path':'CENTRAL/owner.md','sha256':hashlib.sha256((root/'repo/CENTRAL/owner.md').read_bytes()).hexdigest()}]
        auth={'task_id':'TASK','approval':'EXPLICIT_USER_APPROVAL','rows':[row]}
        p=root/'approval.json'; p.write_text(json.dumps(auth))
        return row,p,hashlib.sha256(p.read_bytes()).hexdigest()

    def validate(self,root,rows,path,digest,phase='verify'):
        try: from tools.relocation_validation import validate_rows
        except ImportError: self.fail('R3 shipping validation seam is absent')
        return validate_rows(root/'repo',rows,path,digest,'TASK',phase=phase)

    def test_independent_safe_row_continues_unknown_row_stops(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); row,p,digest=self.fixture(root)
            unsafe={**row,'row_id':'unknown','provenance':'UNKNOWN'}
            auth=json.loads(p.read_text()); auth['rows'].append(unsafe); p.write_text(json.dumps(auth)); digest=hashlib.sha256(p.read_bytes()).hexdigest()
            result=self.validate(root,[unsafe,row],p,digest)
            self.assertEqual(['STOP_ROW','VALIDATED'],[r['decision'] for r in result])
            self.assertTrue(all(r['movement_authorized'] is False for r in result))

    def test_missing_source_requires_preserved_exact_pre_move_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); row,p,digest=self.fixture(root)
            proof=Path(row['external_root'])/'source-inventory.json'
            # Windows preserves equivalent case/short-name spellings in saved
            # manifests; compare normalized literal identity after relocation.
            proof.write_text(json.dumps({'task_id':'TASK','source':row['source'].upper() if os.name=='nt' else row['source'],
                'observation':'PRE_MOVE_SOURCE_INVENTORY','inventory':row['inventory']}),encoding='utf-8')
            shutil.rmtree(row['source'])  # disposable fixture only
            self.assertEqual('STOP_ROW',self.validate(root,[row],p,digest)[0]['decision'])
            row['source_inventory_reference']={'path':str(proof),'sha256':hashlib.sha256(proof.read_bytes()).hexdigest()}
            p.write_text(json.dumps({'task_id':'TASK','approval':'EXPLICIT_USER_APPROVAL','rows':[row]}))
            digest=hashlib.sha256(p.read_bytes()).hexdigest()
            result=self.validate(root,[row],p,digest)
            self.assertEqual('VALIDATED',result[0]['decision'],result)
            observed=json.loads(proof.read_text()); observed['source']=str(root/'repo/HISTORY/backup/different-source')
            proof.write_text(json.dumps(observed)); row['source_inventory_reference']['sha256']=hashlib.sha256(proof.read_bytes()).hexdigest()
            p.write_text(json.dumps({'task_id':'TASK','approval':'EXPLICIT_USER_APPROVAL','rows':[row]})); digest=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual('STOP_ROW',self.validate(root,[row],p,digest)[0]['decision'])
            proof.write_text('{}')
            self.assertEqual('STOP_ROW',self.validate(root,[row],p,digest)[0]['decision'])

    def test_full_inventory_hash_rollback_and_live_refs_are_enforced(self):
        for variant in ('tamper','missing','extra','rollback','live_ref','traversal','authority_hash','unlisted_owner','uppercase','encoded','inside_checkout'):
            with self.subTest(variant=variant),tempfile.TemporaryDirectory() as directory:
                root=Path(directory); row,p,digest=self.fixture(root)
                if variant=='tamper': (Path(row['destination'])/'unique.txt').write_bytes(b'tamper')
                if variant=='missing': (Path(row['destination'])/'unique.txt').unlink()
                if variant=='extra': (Path(row['destination'])/'extra.txt').write_bytes(b'extra')
                if variant=='rollback': (Path(row['rollback'])/'unique.txt').write_bytes(b'bad')
                if variant=='live_ref': (root/'repo/CENTRAL/owner.md').write_text(row['source'])
                if variant=='traversal': row['inventory'][0]['path']='../unique.txt'
                if variant=='authority_hash': digest='0'*64
                if variant=='unlisted_owner': (root/'repo/CENTRAL/other-owner.md').write_text(row['source'])
                if variant=='uppercase': (root/'repo/CENTRAL/owner.md').write_text(row['source'].upper())
                if variant=='encoded': (root/'repo/CENTRAL/owner.md').write_text(row['source'].replace('aborted','%61borted'))
                if variant=='inside_checkout':
                    row['external_root']=str(root); row['destination']=str(root/'repo/dest'); row['rollback']=str(root/'repo/roll')
                if variant in {'live_ref','uppercase','encoded'}:
                    row['reference_inventory']=[{'path':'CENTRAL/owner.md','sha256':hashlib.sha256((root/'repo/CENTRAL/owner.md').read_bytes()).hexdigest()}]
                if variant in {'live_ref','uppercase','encoded','inside_checkout','traversal'}:
                    p.write_text(json.dumps({'task_id':'TASK','approval':'EXPLICIT_USER_APPROVAL','rows':[row]})); digest=hashlib.sha256(p.read_bytes()).hexdigest()
                result=self.validate(root,[row],p,digest)
                self.assertEqual('STOP_ROW',result[0]['decision'],result)
                self.assertTrue(Path(row['source']).is_dir())
