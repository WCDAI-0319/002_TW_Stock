import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.research_conclusion_regression_audit import audit, registry_digest, claim_digest


class ResearchConclusionTests(unittest.TestCase):
    def fixture(self, root):
        (root / 'proof.md').write_text('verified causal result', encoding='utf-8')
        q = dict(question_id='CAPTURE', scope=['JOB4'], canonical_conclusion='Leaders are held; capital dilution remains.',
                 status='SUPPORTED', evidence_pointers=['proof.md'],
                 evidence_hashes={'proof.md': hashlib.sha256(b'verified causal result').hexdigest()},
                 established_by_tasks=['PRIOR'], supersedes=[], still_unknown=['best routing'],
                 rejected_repairs=['YELLOW_DELAY'], allowed_reopen_conditions=['NEW_CONTRARY_EVIDENCE'],
                 tested_paths=['YELLOW_DELAY','RET20_REVENUE'],
                 path_dispositions={'YELLOW_DELAY':'REJECTED','RET20_REVENUE':'TESTED_SUPPORTED'},last_verified_main_sha='a' * 40)
        return {'schema_version': 1, 'questions': [q]}

    def test_unsupported_conclusion_downgrade_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); previous=self.fixture(root); current=copy.deepcopy(previous)
            current['questions'][0]['status']='OPEN'
            self.assertIn('UNSUPPORTED_CONCLUSION_CHANGE:CAPTURE', audit(current, root, previous=previous))

    def test_rejection_taxonomy_addition_is_durable_without_relabeling_prior_claim(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); previous=self.fixture(root); current=copy.deepcopy(previous)
            current['questions'][0]['rejection_taxonomy']={'YELLOW_DELAY':'REJECTED_LOCAL_TRADEOFF'}
            self.assertEqual([],audit(current,root,previous=previous))
            bad=copy.deepcopy(current);del bad['questions'][0]['rejection_taxonomy']
            self.assertIn('REJECTION_TAXONOMY_REGRESSION:CAPTURE',audit(bad,root,previous=current))
            bad=copy.deepcopy(current);bad['questions'][0]['rejection_taxonomy']['YELLOW_DELAY']='REJECTED_INVALID'
            self.assertIn('REJECTION_TAXONOMY_REGRESSION:CAPTURE',audit(bad,root,previous=current))
            bad=copy.deepcopy(current);bad['questions'][0]['rejection_taxonomy']['YELLOW_DELAY']='UNKNOWN'
            self.assertIn('INVALID_REJECTION_TAXONOMY:CAPTURE',audit(bad,root,previous=current))

    def test_terminal_must_inherit_applicable_fact_and_not_resurrect_rejected_path(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); registry=self.fixture(root)
            manifest={'task_id':'TASK','status':'COMPLETE','mainline_job':'JOB4',
                      'registry_sha256':registry_digest(registry),'inherited_conclusions':[],
                      'path_claims':[{'question_id':'CAPTURE','path_id':p,'status':'REJECTED' if p=='YELLOW_DELAY' else 'TESTED_SUPPORTED'} for p in q_paths(registry)]}
            self.assertIn('MISSING_INHERITED_CONCLUSION:CAPTURE', audit(registry,root,manifest=manifest))
            q=registry['questions'][0]
            manifest['inherited_conclusions']=[{'question_id':'CAPTURE','status':'SUPPORTED','canonical_conclusion':q['canonical_conclusion']}]
            contract={'task_id':'TASK','mainline_job':'JOB4','status':'COMPLETE'}
            self.assertEqual([], audit(registry,root,manifest=manifest,contract=contract))
            manifest['path_claims']=[{'question_id':'CAPTURE','path_id':'YELLOW_DELAY','status':'UNTESTED'}]
            self.assertIn('RESURRECTED_REJECTED_PATH:CAPTURE:YELLOW_DELAY',audit(registry,root,manifest=manifest))

    def test_missing_identity_scope_erasure_and_tested_path_denial_fail(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); registry=self.fixture(root); current=copy.deepcopy(registry)
            current['questions'][0]['scope']=[]
            self.assertTrue(audit(current,root,previous=registry))
            current=copy.deepcopy(registry);current['questions'][0]['allowed_reopen_conditions']=['ANYTHING']
            self.assertTrue(audit(current,root,previous=registry))
            self.assertTrue(audit(registry,root,manifest={'inherited_conclusions':[]}))
            manifest={'mainline_job':'JOB4','inherited_conclusions':[registry['questions'][0]],
                      'path_claims':[{'question_id':'CAPTURE','path_id':'RET20_REVENUE','status':'UNTESTED'}]}
            self.assertIn('DENIED_TESTED_PATH:CAPTURE:RET20_REVENUE',audit(registry,root,manifest=manifest))

    def test_duplicate_evidence_is_not_new_contrary_information(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); old=self.fixture(root); new=copy.deepcopy(old)
            (root/'duplicate.md').write_bytes((root/'proof.md').read_bytes())
            new['questions'][0].update(status='OPEN',reopen_record={'condition':'NEW_CONTRARY_EVIDENCE',
                'reason':'duplicate','evidence_pointers':['duplicate.md'],
                'evidence_hashes':{'duplicate.md':old['questions'][0]['evidence_hashes']['proof.md']}})
            self.assertTrue(audit(new,root,previous=old))

    def test_terminal_identity_hash_and_path_coverage_are_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);registry=self.fixture(root)
            contract={'task_id':'TASK','mainline_job':'JOB4','status':'COMPLETE'}
            good={**contract,'registry_sha256':registry_digest(registry),
                'inherited_conclusions':[registry['questions'][0]],
                'path_claims':[{'question_id':'CAPTURE','path_id':'YELLOW_DELAY','status':'REJECTED'},
                               {'question_id':'CAPTURE','path_id':'RET20_REVENUE','status':'REUSED'}]}
            self.assertEqual([],audit(registry,root,manifest=good,contract=contract))
            for field,value in [('task_id','OTHER'),('mainline_job','JOB9'),('status','ACTIVE'),('registry_sha256','0'*64)]:
                bad=copy.deepcopy(good);bad[field]=value
                with self.subTest(field=field): self.assertTrue(audit(registry,root,manifest=bad,contract=contract))
            for paths in (None,[],good['path_claims']*2,
                          [{'question_id':'CAPTURE','path_id':'NEW_PATH','status':'REUSED'}],
                          [{'question_id':'CAPTURE','path_id':'RET20_REVENUE','status':'FALSIFIED'}]):
                bad=copy.deepcopy(good);bad['path_claims']=paths
                self.assertTrue(audit(registry,root,manifest=bad,contract=contract))

    def test_changed_source_hash_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); registry=self.fixture(root)
            (root/'proof.md').write_text('changed evidence',encoding='utf-8')
            self.assertIn('EVIDENCE_HASH_MISMATCH:CAPTURE:proof.md',audit(registry,root))

    def test_reconciliation_binds_each_change_and_independent_review(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old=self.fixture(root);new=copy.deepcopy(old)
            new['questions'][0]['status']='OPEN'
            (root/'contrary.md').write_text('A changed carrier has measured contrary results.')
            evidence={'contrary.md':hashlib.sha256((root/'contrary.md').read_bytes()).hexdigest()}
            change={'condition':'ENGINE_CARRIER_STATE_OR_SOURCE_CHANGE_WITH_RECONCILIATION',
                'reason':'new carrier','contrary_observation':'The changed carrier excludes previously held identities.',
                'previous_claim_sha256':claim_digest(old['questions'][0]),
                'replacement_claim_sha256':claim_digest(new['questions'][0]),
                'evidence_pointers':['contrary.md'],'evidence_hashes':evidence}
            old['questions'][0]['allowed_reopen_conditions'].append(change['condition'])
            new['questions'][0]['allowed_reopen_conditions'].append(change['condition'])
            change['previous_claim_sha256']=claim_digest(old['questions'][0])
            change['replacement_claim_sha256']=claim_digest(new['questions'][0])
            new['questions'][0]['reopen_record']=change
            self.assertTrue(audit(new,root,previous=old))
            review={'disposition':'ACCEPTED','reviewer_role':'INDEPENDENT_REVIEWER','rationale':'Reconciled old and new carrier.'}
            review.update({k:change[k] for k in ('previous_claim_sha256','replacement_claim_sha256','evidence_hashes')})
            raw=json.dumps(review).encode();(root/'review.json').write_bytes(raw)
            change.update(review_artifact='review.json',review_sha256=hashlib.sha256(raw).hexdigest())
            self.assertEqual([],audit(new,root,previous=old))
            later=copy.deepcopy(new);later['questions'][0]['canonical_conclusion']='A different unsupported claim.'
            self.assertTrue(audit(later,root,previous=new))

    def test_ci_compares_whole_push_not_only_last_commit(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);registry=self.fixture(root);(root/'CENTRAL').mkdir()
            reg=root/'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
            reg.write_text(json.dumps(registry))
            (root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps({'status':'ACTIVE'}))
            def git(*args):return subprocess.check_output(['git',*args],cwd=root,stderr=subprocess.DEVNULL,text=True).strip()
            git('init');git('config','user.name','Fixture');git('config','user.email','fixture@example.invalid')
            git('add','.');git('commit','-m','verified base');base=git('rev-parse','HEAD')
            registry['questions'][0]['status']='OPEN';reg.write_text(json.dumps(registry))
            git('add','.');git('commit','-m','unsupported downgrade')
            (root/'unrelated.md').write_text('neutral');git('add','.');git('commit','-m','neutral last commit')
            command=[sys.executable,str(Path(__file__).resolve().parents[1]/'tools/research_conclusion_regression_audit.py'),'--repo',str(root)]
            run=subprocess.run(command,env={**os.environ,'CI_AUDIT_BASE':base},text=True,capture_output=True)
            self.assertEqual(2,run.returncode)
            self.assertIn('UNSUPPORTED_CONCLUSION_CHANGE',run.stdout)

    def test_semantic_review_requires_real_report_and_two_typed_reviewers(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);registry=self.fixture(root)
            (root/'report.md').write_text('Inherited conclusions and evidence are consistent.')
            digest=hashlib.sha256((root/'report.md').read_bytes()).hexdigest()
            contract={'task_id':'TASK','mainline_job':'JOB4','status':'COMPLETE','research_knowledge_required':True,'terminal_evidence':'report.md'}
            manifest={**contract,'registry_sha256':registry_digest(registry),'inherited_conclusions':[registry['questions'][0]],
                'path_claims':[{'question_id':'CAPTURE','path_id':p,'status':s} for p,s in registry['questions'][0]['path_dispositions'].items()]}
            def run(reviewers,report_path='report.md',report_hash=digest):
                c={**contract,'terminal_evidence':report_path}
                record={'status':'PASS','unresolved_findings':[],'task_id':'TASK','report_sha256':report_hash,
                    'registry_sha256':registry_digest(registry),'independent_reviewers':reviewers}
                raw=json.dumps(record).encode();(root/'review.json').write_bytes(raw)
                m={**manifest,'semantic_review':{'report_path':report_path,'report_sha256':report_hash,
                    'review_record_path':'review.json','review_record_sha256':hashlib.sha256(raw).hexdigest()}}
                return audit(registry,root,manifest=m,contract=c)
            self.assertEqual([],run(['spec-reviewer','standards-reviewer']))
            for reviewers in ('AB',[None,''],['same','same'],['one']):
                with self.subTest(reviewers=reviewers): self.assertTrue(run(reviewers))
            self.assertTrue(run(['spec','standards'],None,None))
            self.assertTrue(run(['spec','standards'],'report.md',None))


def q_paths(registry): return registry['questions'][0]['tested_paths']
