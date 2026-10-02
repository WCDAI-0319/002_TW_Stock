"""Adversarial checks for policy WHEN, skill HOW and lifecycle completeness."""
import copy
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from tests import test_model_version_audit as model_fixtures
import tempfile
import unittest
from pathlib import Path

from tools import skill_router as router
from tools import gov_ai_routing_audit as rule_audit
from tools.workflow_policy_projection import verify, ProjectionError

ROOT = Path(__file__).resolve().parents[1]


class LeanValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.policy = json.loads((ROOT/'CENTRAL/SKILL_ROUTING_POLICY.json').read_text())
        for name in ('WORKSPACE_POLICY.md','SKILL_ROUTING_POLICY.json','AI_RUNTIME_LEVELS.json'):
            path = self.root/'CENTRAL'/name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((ROOT/'CENTRAL'/name).read_bytes())
        shutil.copytree(ROOT/'SKILLS', self.root/'SKILLS')

    def metadata(self, task_class='governance_repair'):
        return {'task_id':'FIXTURE','task_class':task_class,
                'use_skills':'SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md',
                'dispatch_base_commit':'a'*40}

    def resolve(self, metadata):
        return router.resolve_skill_chain(metadata,self.policy,self.root,self.root/'global')

    def require_api(self, name):
        self.assertTrue(callable(getattr(router,name,None)),name+' must enforce selected-skill completeness')
        return getattr(router,name)

    def test_required_declared_skill_omission_is_not_silently_filled(self):
        m=self.metadata();m['use_skills']='SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md'
        with self.assertRaisesRegex(router.RoutingError,'omitted'):
            self.resolve(m)

    def test_irrelevant_project_skill_cannot_expand_reads(self):
        m=self.metadata();m['use_skills']+=', SKILLS/validation/SKILL.md'
        with self.assertRaisesRegex(router.RoutingError,'irrelevant'):
            self.resolve(m)

    def test_required_field_cannot_smuggle_unselected_domain(self):
        m=self.metadata();m['required_skills']='SKILLS/validation/SKILL.md'
        with self.assertRaisesRegex(router.RoutingError,'irrelevant'):
            self.resolve(m)

    def test_global_alias_cannot_smuggle_unselected_project_domain(self):
        m=self.metadata('governance_audit')
        m['use_skills']='SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, global:validation'
        with self.assertRaisesRegex(router.RoutingError,'irrelevant'):
            self.resolve(m)

    def test_changed_when_projection_cannot_be_second_owner(self):
        path=self.root/'CENTRAL/SKILL_ROUTING_POLICY.json'
        p=json.loads(path.read_text());p['project_primary_skills']['governance_repair'].remove('SKILLS/backup/SKILL.md')
        path.write_text(json.dumps(p))
        with self.assertRaisesRegex(ProjectionError,'skill.*drift'):
            verify(self.root)

    def test_dispatch_base_selection_reads_git_policy_as_utf8(self):
        from tools.workflow_policy_projection import canonical_contract, generate
        p=self.root/'CENTRAL/WORKSPACE_POLICY.md';text=p.read_text(encoding='utf-8');contract,_=canonical_contract(text)
        contract['description']='治理責任 — unicode source'
        import re
        text=re.sub(r'```workflow-routing-projection\s*\n.*?\n```','```workflow-routing-projection\n'+json.dumps(contract,ensure_ascii=False)+'\n```',text,flags=re.S)
        p.write_text(text,encoding='utf-8');generate(self.root)
        def git(*a):return subprocess.check_output(['git',*a],cwd=self.root,text=True).strip()
        git('init','--initial-branch=main');git('config','core.autocrlf','false');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
        git('add','.');git('commit','-m','unicode policy fixture');base=git('rev-parse','HEAD')
        input_path=self.root/'input.md';input_path.write_text('task_class: governance_repair\nuse_skills: SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md\n')
        result=subprocess.run([sys.executable,str(ROOT/'tools/skill_router.py'),'selection','--repo',str(self.root),'--input',str(input_path),'--base',base],capture_output=True,text=True)
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)

    def fixture_skill(self):
        path=self.root/'SKILLS/workspace-hygiene/SKILL.md'
        payload={'owner':'SKILLS/workspace-hygiene/SKILL.md','checks':[{'id':'fixture','argv':['python','fixture_check.py'],'sources':['fixture_check.py']}], 'major_checks':[]}
        path.write_text('# Fixture HOW\n```skill-postchecks\n'+json.dumps(payload)+'\n```\n')
        (self.root/'fixture_check.py').write_text("from pathlib import Path\nPath('observed.txt').write_text('selected only')\n")
        self.policy['project_primary_skills']['governance_audit']=['SKILLS/workspace-hygiene/SKILL.md']
        return {'task_id':'FIXTURE','task_class':'governance_audit','use_skills':'SKILLS/workspace-hygiene/SKILL.md','dispatch_base_commit':'a'*40}

    def completion(self):
        m=self.fixture_skill()
        run=self.require_api('execute_skill_checks')
        receipts=run(self.root,m,self.policy,input_blob='b'*40,status='COMPLETE',evidence='report.md')
        return m,{'schema_version':1,'task_id':'FIXTURE','authorized_input_blob':'b'*40,'base_commit':'a'*40,'status':'COMPLETE','skill_completion':receipts}

    def test_selected_check_executes_unselected_broken_domain_is_not_read(self):
        m,manifest=self.completion()
        (self.root/'SKILLS/validation/SKILL.md').write_text('INVALID UNSELECTED DOMAIN')
        self.assertEqual('selected only',(self.root/'observed.txt').read_text())
        self.require_api('verify_skill_completion')(self.root,m,self.policy,manifest,input_blob='b'*40,status='COMPLETE')

    def test_missing_completion_receipt_fails_closed(self):
        m=self.fixture_skill()
        with self.assertRaisesRegex(router.RoutingError,'receipt'):
            self.require_api('verify_skill_completion')(self.root,m,self.policy,{},input_blob='b'*40,status='COMPLETE')

    def test_wrong_input_or_stale_how_receipt_is_rejected(self):
        m,manifest=self.completion();verify_receipts=self.require_api('verify_skill_completion')
        with self.assertRaisesRegex(router.RoutingError,'binding'):
            verify_receipts(self.root,m,self.policy,manifest,input_blob='c'*40,status='COMPLETE')
        (self.root/'SKILLS/workspace-hygiene/SKILL.md').write_text((self.root/'SKILLS/workspace-hygiene/SKILL.md').read_text()+'\nchanged HOW\n')
        with self.assertRaisesRegex(router.RoutingError,'hash'):
            verify_receipts(self.root,m,self.policy,manifest,input_blob='b'*40,status='COMPLETE')

    def test_failed_or_duplicate_check_cannot_claim_complete(self):
        m,manifest=self.completion();v=self.require_api('verify_skill_completion')
        checks=manifest['skill_completion']['receipts'][0]['checks'];checks[0]['exit_code']=1
        with self.assertRaisesRegex(router.RoutingError,'check'):
            v(self.root,m,self.policy,manifest,input_blob='b'*40,status='COMPLETE')
        checks[0]['exit_code']=0;checks.append(copy.deepcopy(checks[0]))
        with self.assertRaisesRegex(router.RoutingError,'check'):
            v(self.root,m,self.policy,manifest,input_blob='b'*40,status='COMPLETE')

    def test_blocked_work_still_requires_successful_closure_postchecks(self):
        m,manifest=self.completion()
        manifest['status']='BLOCKED';manifest['skill_completion']['status']='BLOCKED'
        manifest['skill_completion']['receipts'][0]['checks'][0]['exit_code']=1
        with self.assertRaisesRegex(router.RoutingError,'check'):
            self.require_api('verify_skill_completion')(self.root,m,self.policy,manifest,input_blob='b'*40,status='BLOCKED')

    def test_model_write_requires_validation_even_if_class_is_documentation(self):
        api=self.require_api('required_project_skills')
        selected=api({'task_class':'documentation'},self.policy,changed_paths=['MODEL/modules/Sizing/V1/MODULE_VERSION.json'])
        self.assertIn('SKILLS/validation/SKILL.md',selected)

    def test_major_node_retains_skill_owned_full_checks(self):
        api=self.require_api('selected_check_commands')
        m=self.metadata();checks=api(self.root,m,self.policy)
        self.assertTrue(any(x['id']=='governance_full_regressions' for x in checks))
        for cls in ('validation','freeze_validation','release'):
            required=self.require_api('required_project_skills')({'task_class':cls},self.policy)
            m={'task_class':cls,'use_skills':', '.join(required)}
            checks=api(self.root,m,self.policy)
            self.assertTrue(any(x['id']=='model_full_regressions' for x in checks),cls)

    def test_rule_audit_rejects_duplicate_how_and_unconditional_bypass(self):
        api=getattr(rule_audit,'responsibility_conflicts',None)
        self.assertTrue(callable(api),'Rule Audit must detect WHEN/HOW responsibility conflicts')
        for relative in ('tools/validate_terminal_evidence.ps1','tools/finalize_dispatch.ps1','.github/workflows/governance.yml'):
            p=self.root/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/relative).read_bytes())
        conflicts=api(self.root);self.assertEqual([],conflicts)
        with (self.root/'tools/validate_terminal_evidence.ps1').open('a') as f:f.write('\npython tools/model_version_audit.py --mode cutover\n')
        self.assertTrue(any('bypass' in x for x in api(self.root)))
        skill=self.root/'SKILLS/research/SKILL.md'
        with skill.open('a') as f:f.write('\n```skill-postchecks\n'+json.dumps({'owner':'SKILLS/research/SKILL.md','checks':[{'id':'model_lifecycle','argv':['python','tools/model_version_audit.py']}], 'major_checks':[]})+'\n```\n')
        self.assertTrue(any('HOW' in x or 'procedure' in x for x in api(self.root)))


class ExecutedRoutingFixtures(unittest.TestCase):
    setUp=LeanValidationTests.setUp
    completion=LeanValidationTests.completion
    fixture_skill=LeanValidationTests.fixture_skill
    require_api=LeanValidationTests.require_api
    # Reuse disposable sources and the actual final Skill command declarations.
    # Stub domain tools prove invocation/selection, not model/research truth.
    def test_all_major_routes_execute_their_owned_full_commands(self):
        def git(*a):return subprocess.check_output(['git',*a],cwd=self.root,text=True).strip()
        git('init','--initial-branch=main')
        for cls,full in [('validation','model_full_regressions'),('freeze_validation','model_full_regressions'),('release','model_full_regressions'),('governance_repair','governance_full_regressions')]:
            required=router.required_project_skills({'task_class':cls},self.policy)
            metadata={'task_id':'FIXTURE','task_class':cls,'use_skills':', '.join(required),'dispatch_base_commit':'a'*40}
            checks=router.selected_check_commands(self.root,metadata,self.policy)
            suites=set()
            for check in checks:
                argv=check['argv']
                if argv[:3]==['python','-m','unittest']:suites.update(argv[3:])
                elif argv[0]=='python':
                    tool=self.root/argv[1];tool.parent.mkdir(parents=True,exist_ok=True)
                    tool.write_text('print("disposable selected command")\n',encoding='utf-8')
                for source in check.get('sources',[]):
                    path=self.root/source
                    if not path.exists():path.parent.mkdir(parents=True,exist_ok=True);path.write_text('# fixture source\n')
            (self.root/'tests').mkdir(exist_ok=True);(self.root/'tests/__init__.py').write_text('')
            for suite in suites:
                (self.root/(suite.replace('.','/')+'.py')).write_text('import unittest\nclass Probe(unittest.TestCase):\n def test_selected(self): self.assertTrue(True)\n')
            from unittest.mock import patch
            with patch('tools.model_reference_ownership_audit.prepare_sparse_recovery', return_value=[]) as preparation:
                receipts=router.execute_skill_checks(self.root,metadata,self.policy,input_blob='b'*40,status='COMPLETE',evidence='report.md',terminal_manifest='terminal.json')
            self.assertEqual(cls != 'governance_repair', preparation.called,
                             'sparse domain preparation must follow selected Validation ownership')
            results=[c for r in receipts['receipts'] for c in r['checks']]
            self.assertIn(full,[c['id'] for c in results]);self.assertTrue(all(c['exit_code']==0 for c in results),cls)

    def test_supporting_skill_cannot_escape_completion_receipt(self):
        metadata,manifest=self.completion()
        self.policy['task_classes']['governance_audit']=['global:fixture-method']
        with self.assertRaisesRegex(router.RoutingError,'supporting skill receipt'):
            router.verify_skill_completion(self.root,metadata,self.policy,manifest,input_blob='b'*40,status='COMPLETE')

    def test_rule_audit_catches_injected_when_and_renamed_same_command(self):
        path=self.root/'SKILLS/research/SKILL.md';text=path.read_text(encoding='utf-8')
        import re
        block=router.load_skill_procedure(self.root,'SKILLS/research/SKILL.md')
        block['when_owner']='SKILLS/research/SKILL.md'
        block['checks'].append({'id':'renamed_projection','argv':['python','tools/workflow_policy_projection.py','--repo','{repo}'],'sources':[]})
        text=re.sub(r'```skill-postchecks\s*\n.*?\n```',lambda _: '```skill-postchecks\n'+json.dumps(block)+'\n```',text,flags=re.S)
        path.write_text(text,encoding='utf-8');conflicts=rule_audit.responsibility_conflicts(self.root)
        self.assertTrue(any('WHEN' in c for c in conflicts));self.assertTrue(any('HOW command' in c for c in conflicts))


class CommittedCompletionFixtures(unittest.TestCase):
    setUp=LeanValidationTests.setUp
    def committed_fixture(self):
        from tools.workflow_policy_projection import canonical_contract,generate
        import re
        def git(*a):return subprocess.check_output(['git',*a],cwd=self.root,text=True).strip()
        for relative in ['tools/skill_router.py','tools/workflow_policy_projection.py','tools/job_controller.py']:
            path=self.root/relative;path.parent.mkdir(exist_ok=True);path.write_bytes((ROOT/relative).read_bytes())
        for name in ['workspace-hygiene','rule_audit']:
            path=self.root/f'SKILLS/{name}/SKILL.md'
            procedure={'owner':f'SKILLS/{name}/SKILL.md','checks':[{'id':name,'argv':['python','probe.py',name],'sources':['probe.py']}],'major_checks':[],'manual_checks':[]}
            path.write_text('```skill-postchecks\n'+json.dumps(procedure)+'\n```')
        (self.root/'probe.py').write_text('import sys\nfrom pathlib import Path\nwith Path("executed.txt").open("a") as f:f.write(sys.argv[1]+"\\n")\n')
        (self.root/'tests').mkdir();(self.root/'tests/__init__.py').write_text('')
        (self.root/'tests/fixture_universal.py').write_text('import unittest\nclass Universal(unittest.TestCase):\n def test_integrity(self): self.assertTrue(True)\n')
        path=self.root/'CENTRAL/WORKSPACE_POLICY.md';text=path.read_text(encoding='utf-8');contract,_=canonical_contract(text)
        contract['universal_ci_tests']=['tests.fixture_universal']
        path.write_text(re.sub(r'```workflow-routing-projection\s*\n.*?\n```',lambda _: '```workflow-routing-projection\n'+json.dumps(contract)+'\n```',text,flags=re.S),encoding='utf-8');generate(self.root)
        policy=router.load_policy(self.root/'CENTRAL/SKILL_ROUTING_POLICY.json')
        (self.root/'.gitignore').write_text('executed.txt\n')
        git('init','--initial-branch=main');git('config','core.autocrlf','false');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
        git('add','.');git('commit','-m','base');base=git('rev-parse','HEAD')
        metadata={'task_id':'FIXTURE','task_class':'governance_audit','use_skills':'SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md','dispatch_base_commit':base,'input_blob':'b'*40,'status':'COMPLETE','terminal_status_sync_token':'FIXTURETOKEN'}
        completion=router.execute_skill_checks(self.root,metadata,policy,input_blob='b'*40,status='COMPLETE',evidence='report.md')
        manifest={'task_id':'FIXTURE','authorized_input_blob':'b'*40,'base_commit':base,'status':'COMPLETE','terminal_status_sync_token':'FIXTURETOKEN','terminal_evidence':'report.md','skill_completion':completion}
        (self.root/'report.md').write_text('Task: FIXTURE\nStatus: COMPLETE\nterminal_status_sync_token: FIXTURETOKEN\n')
        (self.root/'CENTRAL/CURRENT_STATUS.md').write_text('terminal_status_sync_token: FIXTURETOKEN\n')
        (self.root/'terminal.json').write_text(json.dumps(manifest))
        (self.root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').write_text(json.dumps({'task_id':'FIXTURE','current_task':metadata,'terminal_manifest':'terminal.json','terminal_evidence':'report.md','status':'COMPLETE','base_commit':base}))
        git('add','.');git('commit','-m','terminal');(self.root/'executed.txt').unlink()
        argv=[sys.executable,str(ROOT/'tools/skill_router.py'),'ci','--repo',str(self.root)]
        return manifest,metadata,argv

    def test_ci_checks_committed_selected_receipts_then_executes_only_that_route(self):
        manifest,metadata,argv=self.committed_fixture()
        result=subprocess.run(argv,capture_output=True,text=True);self.assertEqual(0,result.returncode,result.stdout+result.stderr)
        self.assertEqual({'workspace-hygiene','rule_audit'},set((self.root/'executed.txt').read_text().splitlines()))
        manifest['skill_completion']['receipts'].pop();(self.root/'terminal.json').write_text(json.dumps(manifest))
        result=subprocess.run(argv,capture_output=True,text=True);self.assertNotEqual(0,result.returncode);self.assertIn('receipt set mismatch',result.stdout)

    def test_ci_rejects_conflicting_nested_status_and_base(self):
        manifest,metadata,argv=self.committed_fixture()
        pointer=self.root/'CENTRAL/ACTIVE_JOB_CONTRACT.json';original=json.loads(pointer.read_text())
        for key,value in [('status','BLOCKED'),('dispatch_base_commit','c'*40)]:
            changed=copy.deepcopy(original);changed['current_task'][key]=value;pointer.write_text(json.dumps(changed))
            result=subprocess.run(argv,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode,key+' cannot disagree with terminal identity')

    def test_ci_rejects_conflicting_report_and_token(self):
        manifest,metadata,argv=self.committed_fixture()
        for report in ['Task: ANOTHER\nStatus: BLOCKED\nterminal_status_sync_token: FIXTURETOKEN\n','Task: FIXTURE\nStatus: COMPLETE\nterminal_status_sync_token: WRONGTOKEN\n']:
            (self.root/'report.md').write_text(report)
            result=subprocess.run(argv,capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode,'primary report identity cannot disagree')

    def test_candidate_formation_keeps_validation_full_checks(self):
        metadata={'task_class':'optimize'}
        metadata['use_skills']=', '.join(router.required_project_skills(metadata,self.policy))
        self.assertIn('model_full_regressions',[c['id'] for c in router.selected_check_commands(self.root,metadata,self.policy)])

    def test_ci_rejects_incomplete_roadmap_blocked_closure(self):
        manifest,metadata,argv=self.committed_fixture()
        metadata.update(status='BLOCKED',execution_scope='ROADMAP_JOB')
        manifest['status']='BLOCKED';manifest['skill_completion']['status']='BLOCKED'
        (self.root/'terminal.json').write_text(json.dumps(manifest))
        pointer=self.root/'CENTRAL/ACTIVE_JOB_CONTRACT.json';p=json.loads(pointer.read_text());p.update(status='BLOCKED',current_task=metadata);pointer.write_text(json.dumps(p))
        (self.root/'report.md').write_text('Task: FIXTURE\nStatus: BLOCKED\nterminal_status_sync_token: FIXTURETOKEN\n')
        result=subprocess.run(argv,capture_output=True,text=True)
        self.assertNotEqual(0,result.returncode,'Roadmap BLOCKED requires exhaustion evidence regardless of Skill class')


class SelectedValidationDomainGuardTests(unittest.TestCase):
    # This is Validation-owned HOW; universal terminal fixtures do not invoke it.
    def test_selected_validation_reverse_guard_checks_exact_nested_task_and_missing_candidate_declaration(self):
        fixture = model_fixtures.ReverseModelCompletenessTests('test_registered_candidate_passes_and_preserves_freeze')
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.install_authority()
        fixture.write('MODEL/ARCHITECTURE.md',
                      'Architecture Version: `TEST`\n<!-- FUNCTIONAL_MODULE_LANES: {"Sizing":["Core"]} -->\n')
        fixture.write('MODEL/LATEST_MODEL.md', '<!-- MODULE_VERSION_COMPOSITION: CUTOVER -->\n'
                      '<!-- ARCHITECTURE_VERSION: TEST -->\n| Sizing | `' + fixture.v3 + '` |\n')
        fixture.write('DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv', 'dependency_id,role,consumer_scopes\n')
        (fixture.root / 'tools').mkdir()
        for name in ('model_version_audit.py', 'model_lifecycle_audit.py', 'module_dependency_audit.py'):
            shutil.copy2(ROOT / 'tools' / name, fixture.root / 'tools' / name)
        procedure=router.load_skill_procedure(ROOT,'SKILLS/validation/SKILL.md')
        check=next(c for c in procedure['checks'] if c['id']=='model_lifecycle')
        context={'repo':str(fixture.root),'task_id':'TASK','status':'COMPLETE','evidence':'RESULTS/report.md'}
        command=[sys.executable,str(ROOT/check['argv'][1]),*[a.format(**context) for a in check['argv'][2:]]]
        valid = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)
        fixture.manifest.pop('model_lifecycle')
        fixture.write_json(fixture.scope['terminal_manifest'], fixture.manifest)
        missing = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(0, missing.returncode)
        self.assertIn('MISSING_MODEL_LIFECYCLE_DECLARATION', missing.stdout + missing.stderr)


class BackupPostcheckTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform=='win32','Windows native extended-path recovery')
    def test_scoped_original_can_be_read_from_a_long_recovery_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);relative='/'.join(['historical-originals-'+'x'*65]*3+['raw.txt'])
            disk=Path('\\\\?\\'+str(root/relative));disk.parent.mkdir(parents=True)
            disk.write_bytes(b'raw restore\r\n')
            spec=importlib.util.spec_from_file_location('backup_long',ROOT/'SKILLS/backup/check.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            try:self.assertEqual(b'raw restore\r\n',module.local(root,relative).read_bytes())
            finally:
                disk.unlink();parent=disk.parent
                for _ in range(3):parent.rmdir();parent=parent.parent

    def test_exact_base_tree_pack_restores_without_retaining_ancestor_history(self):
        with tempfile.TemporaryDirectory() as temporary:
            outer=Path(temporary);source=outer/'source';source.mkdir()
            def git(root,*a,**kw):return subprocess.check_output(['git',*a],cwd=root,**kw)
            for name in ('source','fresh'):
                root=outer/name;root.mkdir(exist_ok=True)
                git(root,'init','--initial-branch=main');git(root,'config','core.autocrlf','false')
                git(root,'config','user.name','fixture');git(root,'config','user.email','fixture@example.invalid')
            original=source/'original.txt';original.write_bytes(b'parent\n')
            git(source,'add','.');git(source,'commit','-m','parent')
            parent=git(source,'rev-parse','HEAD',text=True).strip()
            raw=b'exact original\n';original.write_bytes(raw)
            git(source,'add','.');git(source,'commit','-m','base')
            base=git(source,'rev-parse','HEAD',text=True).strip();tree=git(source,'rev-parse','HEAD^{tree}',text=True).strip()
            blob=git(source,'rev-parse','HEAD:original.txt',text=True).strip()
            pack=git(source,'pack-objects','--stdout',input=(base+'\n'+tree+'\n'+blob+'\n').encode())
            fresh=outer/'fresh';(fresh/'current.txt').write_bytes(b'current canonical\n')
            git(fresh,'add','.');git(fresh,'commit','-m','current root')
            folder=fresh/'HISTORY/backup/current';folder.mkdir(parents=True)
            archive=folder/'base-tree.pack';archive.write_bytes(pack)
            record={'source':'original.txt','rollback_mode':'PINNED_GIT','git_blob':blob,'raw_representation':'GIT_BYTES','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
            backup={'task_id':'FIXTURE','base_commit':base,'input_blob':'b'*40,'files':[record],
                'base_archive':{'path':'HISTORY/backup/current/base-tree.pack','bytes':len(pack),'sha256':hashlib.sha256(pack).hexdigest(),'base_tree':tree,'history_boundary':base}}
            (folder/'manifest.json').write_text(json.dumps(backup))
            terminal={'task_id':'FIXTURE','base_commit':base,'authorized_input_blob':'b'*40,'backup_manifest':'HISTORY/backup/current/manifest.json'}
            (fresh/'terminal.json').write_text(json.dumps(terminal))
            spec=importlib.util.spec_from_file_location('backup_restore',ROOT/'SKILLS/backup/check.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            archive.write_bytes(pack+b'tamper')
            with self.assertRaisesRegex(ValueError,'archive'):
                module.restore_base(fresh,'terminal.json')
            archive.write_bytes(pack)
            self.assertTrue(module.restore_base(fresh,'terminal.json')['restored'])
            self.assertEqual(raw,git(fresh,'show',base+':original.txt'))
            self.assertNotEqual(0,subprocess.run(['git','cat-file','-e',parent],cwd=fresh,capture_output=True).returncode)
            self.assertEqual(0,subprocess.run(['git','fsck','--connectivity-only'],cwd=fresh,capture_output=True).returncode)
            self.assertEqual('PASS',module.verify(fresh,'terminal.json')['status'])
            parts=[]
            for index,content in enumerate((pack[:len(pack)//2],pack[len(pack)//2:])):
                part=folder/('base-tree.part'+str(index));part.write_bytes(content)
                parts.append({'path':part.relative_to(fresh).as_posix(),'bytes':len(content),'sha256':hashlib.sha256(content).hexdigest()})
            backup['base_archive'].pop('path');backup['base_archive']['parts']=parts
            (folder/'manifest.json').write_text(json.dumps(backup));archive.unlink()
            self.assertFalse(module.restore_base(fresh,'terminal.json')['restored'])
            (fresh/parts[0]['path']).write_bytes(b'wrong part')
            with self.assertRaisesRegex(ValueError,'archive part'):
                module.restore_base(fresh,'terminal.json')

    def test_raw_restore_passes_but_same_hash_external_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            outer=Path(temporary);root=outer/'repo';root.mkdir()
            def git(*a):return subprocess.check_output(['git',*a],cwd=root,text=True).strip()
            git('init','--initial-branch=main');git('config','core.autocrlf','false');git('config','user.name','fixture');git('config','user.email','fixture@example.invalid')
            raw=b'exact original\n';(root/'original.txt').write_bytes(raw)
            git('add','original.txt');git('commit','-m','fixture');base=git('rev-parse','HEAD')
            folder=root/'HISTORY/backup/current';folder.mkdir(parents=True)
            (folder/'original.txt').write_bytes(raw)
            row={'source':'original.txt','backup':'HISTORY/backup/current/original.txt','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
            backup={'task_id':'FIXTURE','base_commit':base,'input_blob':'b'*40,'files':[row]}
            path=folder/'manifest.json';path.write_text(json.dumps(backup))
            terminal={'task_id':'FIXTURE','base_commit':base,'authorized_input_blob':'b'*40,'backup_manifest':'HISTORY/backup/current/manifest.json'}
            (root/'terminal.json').write_text(json.dumps(terminal))
            spec=importlib.util.spec_from_file_location('backup_skill',ROOT/'SKILLS/backup/check.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
            self.assertEqual('PASS',module.verify(root,'terminal.json')['status'])
            # A classified redundant generation has one pinned rollback index,
            # rather than another physical backup copy. Raw CRLF must survive.
            pinned_raw=raw.replace(b'\n',b'\r\n')
            row.pop('backup');row.update(rollback_mode='PINNED_GIT',
                git_blob=git('rev-parse',base+':original.txt'),
                raw_representation='LF_TO_CRLF',bytes=len(pinned_raw),
                sha256=hashlib.sha256(pinned_raw).hexdigest())
            path.write_text(json.dumps(backup))
            self.assertEqual('PASS',module.verify(root,'terminal.json')['status'])
            row['git_blob']='a'*40;path.write_text(json.dumps(backup))
            with self.assertRaisesRegex(ValueError,'blob'):
                module.verify(root,'terminal.json')
            row.pop('rollback_mode');row.pop('git_blob');row.pop('raw_representation')
            row.update(backup='HISTORY/backup/current/original.txt',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            (outer/'external.txt').write_bytes(raw);row['backup']='../external.txt';path.write_text(json.dumps(backup))
            with self.assertRaisesRegex(ValueError,'outside|relative'):
                module.verify(root,'terminal.json')


class GenericTerminalIdentityTests(unittest.TestCase):
    def test_status_mention_does_not_replace_exact_terminal_identity(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);evidence=root/'report.md'
            evidence.write_text('Task: FIXTURE\nStatus: BLOCKED\nEarlier COMPLETE evidence exists.\n')
            result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/validate_terminal_evidence.ps1'),
                '-RepoPath',str(root),'-Evidence',str(evidence),'-TaskId','FIXTURE','-Status','COMPLETE'],capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode,'a narrative COMPLETE mention cannot override BLOCKED')


if __name__=='__main__': unittest.main()
